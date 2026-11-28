const EWS = (() => {
  const COLORS = { 1: "#2f9e63", 2: "#f0c02a", 3: "#ef8a1d", 4: "#d3303a" };

  const LEVEL_NAMES = { 1: "Normal", 2: "Watch", 3: "Warning", 4: "Emergency" };
  const esc = (t) =>
    String(t == null ? "" : t).replace(/[&<>"']/g, (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  function alertRows(g) {
    return g.alerts.length
      ? g.alerts
          .map((a) => `<li><b>${esc(a.label)}</b>: ${esc(a.subhazard)}<br><small>${esc(a.message)}</small></li>`)
          .join("")
      : "<li>No active alerts</li>";
  }

  // Administrative boundary layers (OCHA COD-AB). Admin 0/1 load at start,
  // admin 2/3 are heavier and load the first time they are switched on.
  const ADMIN_LAYERS = [
    { level: 0, label: "Admin 0 – Country", on: true },
    { level: 1, label: "Admin 1 – Governorates (alert level)", on: true },
    { level: 2, label: "Admin 2 – Districts", on: false },
    { level: 3, label: "Admin 3 – Sub-districts", on: false },
  ];
  const LEVEL_TITLE = { 1: "Governorate", 2: "District", 3: "Sub-district" };

  // COD-AB attribute names: adm{n}_name (English), adm{n}_name1 (Arabic), adm{n}_pcode
  const norm = (level, p) => ({
    level,
    name_en: p[`adm${level}_name`], name_ar: p[`adm${level}_name1`], pcode: p[`adm${level}_pcode`],
    adm1_pcode: p.adm1_pcode, adm1_en: p.adm1_name, adm2_en: p.adm2_name,
  });

  function initMap(elId, url) {
    const el = document.getElementById(elId);
    const boundariesUrl = el.dataset.boundaries;
    // Wheel zoom: a larger wheelPxPerZoomLevel = slower zoom (Leaflet default is 60);
    // zoomSnap 0.25 lets the wheel zoom in smaller steps than a whole level.
    const map = L.map(elId, {
      scrollWheelZoom: false,   // optional: switched on by the tick-box below
      wheelPxPerZoomLevel: 240,
      wheelDebounceTime: 60,
      zoomSnap: 0.25,
    });
    // Fit the whole of Syria inside the map window
    map.fitBounds([
      [32.3, 35.6],  // south-west
      [37.4, 42.4]   // north-east
    ], { padding: [20, 20] });

    // Stacking order: finer boundaries sit above coarser ones, markers on top
    [["adm0", 410], ["adm1", 420], ["adm2", 430], ["adm3", 440], ["markers", 450]].forEach(
      ([name, z]) => (map.createPane(name).style.zIndex = z)
    );

    // Working free tile layers (no API key required)
    const osm = L.tileLayer(
      "https://tile.openstreetmap.de/{z}/{x}/{y}.png",
      {
        maxZoom: 18,
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      }
    );

    const satellite = L.tileLayer(
      "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
      {
        maxZoom: 18,
        attribution:
          "Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community",
      }
    );

    // Both background maps are optional tick-boxes and start switched off

    // Overlays: boundary levels + governorate markers
    const groups = {};
    const overlays = { OpenStreetMap: osm, Satellite: satellite };
    ADMIN_LAYERS.forEach((l) => {
      groups[l.level] = L.layerGroup();
      overlays[l.label] = groups[l.level];
    });
    const markers = L.layerGroup();
    overlays["Governorate markers"] = markers;

    L.control
      .layers(null, overlays, { position: "topright", collapsed: false })
      .addTo(map);

    // Small notice shown if a boundary file has not been installed yet
    const notice = L.control({ position: "bottomleft" });
    notice.onAdd = () => {
      const d = L.DomUtil.create("div", "map-notice");
      d.hidden = true;
      return d;
    };
    notice.addTo(map);
    const showNotice = (text) => {
      const d = notice.getContainer();
      d.textContent = text;
      d.hidden = false;
    };

    // Mouse-wheel zoom is the visitor's choice (off by default, so the page scrolls normally
    // over the map). The choice is remembered in this browser between pages.
    const WHEEL_KEY = "ews.wheelZoom";
    let wheelOn = false;
    try { wheelOn = localStorage.getItem(WHEEL_KEY) === "1"; } catch (e) {}
    const setWheel = (on) => {
      wheelOn = on;
      on ? map.scrollWheelZoom.enable() : map.scrollWheelZoom.disable();
      try { localStorage.setItem(WHEEL_KEY, on ? "1" : "0"); } catch (e) {}
    };
    const wheelCtl = L.control({ position: "topleft" });
    wheelCtl.onAdd = () => {
      const label = L.DomUtil.create("label", "map-toggle leaflet-bar");
      label.title = "Tick to zoom the map with the mouse wheel. Untick to scroll the page normally.";
      const box = L.DomUtil.create("input", "", label);
      box.type = "checkbox";
      box.checked = wheelOn;
      L.DomUtil.create("span", "", label).textContent = "Mouse-wheel zoom";
      box.addEventListener("change", () => setWheel(box.checked));
      L.DomEvent.disableClickPropagation(label);
      return label;
    };
    wheelCtl.addTo(map);
    if (wheelOn) map.scrollWheelZoom.enable();

    // Alert data per governorate (COD-AB p-code -> record), filled once the map data arrives
    const govByPcode = {};
    const loaded = {};

    const popupHtml = (p) => {
      const g = govByPcode[p.adm1_pcode];
      const where = p.level > 1 ? [p.adm2_en, p.adm1_en].filter(Boolean).map(esc).join(", ") : "";
      let h = `<strong>${esc(p.name_en)}</strong> <span dir="rtl" lang="ar">${esc(p.name_ar)}</span>`;
      h += `<div class="pop-sub">${LEVEL_TITLE[p.level]}${where ? " · " + where : ""}${p.pcode ? " · " + esc(p.pcode) : ""}</div>`;
      if (g) {
        h += p.level === 1 ? "" : `<div>Governorate alert level: <b>${LEVEL_NAMES[g.level]}</b></div>`;
        h += `<ul class="pop">${alertRows(g)}</ul>`;
      }
      return h;
    };

    function styleFor(level, f) {
      if (level === 0) return { pane: "adm0", color: "#12262b", weight: 2.5, fill: false, interactive: false };
      if (level === 1) {
        const g = govByPcode[f.properties.adm1_pcode];
        const lv = g ? g.level : 1;
        return {
          pane: "adm1", color: "#12262b", weight: 1.4,
          fillColor: COLORS[lv], fillOpacity: lv === 1 ? 0.22 : 0.55,
        };
      }
      return {
        pane: "adm" + level, color: level === 2 ? "#0e4a57" : "#17697a",
        weight: level === 2 ? 1.2 : 0.8, dashArray: level === 3 ? "3 3" : null,
        fillColor: "#0e4a57", fillOpacity: 0,   // transparent fill keeps hover/click working
      };
    }

    function loadLevel(level) {
      if (loaded[level]) return;
      loaded[level] = true;
      if (!boundariesUrl) return;
      fetch(`${boundariesUrl}?level=${level}`)
        .then((r) => {
          if (!r.ok) throw new Error(r.status);
          return r.json();
        })
        .then((geo) => {
          const layer = L.geoJSON(geo, {
            style: (f) => styleFor(level, f),
            attribution: level === 0 ? "Boundaries: UNCS / OCHA (COD-AB)" : undefined,
            onEachFeature: (f, lyr) => {
              if (level === 0) return;
              const p = norm(level, f.properties);
              lyr.bindTooltip(
                `${esc(p.name_en)} <span dir="rtl" lang="ar">${esc(p.name_ar)}</span>`,
                { sticky: true, className: "bd-tip" }
              );
              lyr.bindPopup(() => popupHtml(p));
              if (level > 1) {
                lyr.on("mouseover", () => lyr.setStyle({ weight: 2.5, fillOpacity: 0.18 }));
                lyr.on("mouseout", () => lyr.setStyle(styleFor(level, f)));
              }
            },
          });
          groups[level].addLayer(layer);
        })
        .catch(() => {
          loaded[level] = false;
          showNotice(`Admin ${level} boundary file not found in the syr_admin_boundaries.geojson folder.`);
        });
    }

    map.on("overlayadd", (e) => {
      ADMIN_LAYERS.forEach((l) => {
        if (e.layer === groups[l.level]) loadLevel(l.level);
      });
    });

    // Load governorate alert data first (polygons are coloured from it), then the default layers
    fetch(url)
      .then((r) => r.json())
      .then((data) => {
        if (!data.governorates) return;
        data.governorates.forEach((g) => {
          govByPcode[g.pcode] = g;
          const m = L.circleMarker([g.lat, g.lon], {
            pane: "markers",
            radius: 4 + g.level,
            color: "#12262b",
            weight: 1,
            fillColor: COLORS[g.level],
            fillOpacity: 0.9,
          }).addTo(markers);

          m.bindPopup(
            `<strong>${esc(g.name_en)}</strong> <span dir="rtl" lang="ar">${esc(g.name_ar)}</span><ul class="pop">${alertRows(g)}</ul>`
          );
          m.bindTooltip(esc(g.name_en));
        });
      })
      .finally(() => {
        markers.addTo(map);
        ADMIN_LAYERS.filter((l) => l.on).forEach((l) => {
          groups[l.level].addTo(map);
          loadLevel(l.level);
        });
      });

    return map;
  }

  function initChart(canvasId, select) {
    const canvas = document.getElementById(canvasId);
    let chart;
    function load() {
      const url =
        canvas.dataset.url + (select.value ? "&gov=" + select.value : "");
      fetch(url)
        .then((r) => r.json())
        .then((d) => {
          const line = (label, color, v) => ({
            label,
            data: d.labels.map(() => v),
            borderColor: color,
            borderDash: [6, 4],
            pointRadius: 0,
            borderWidth: 1.5,
          });
          const cfg = {
            type: "line",
            data: {
              labels: d.labels,
              datasets: [
                {
                  label: d.scope,
                  data: d.values,
                  borderColor: "#0e4a57",
                  backgroundColor: "#0e4a57",
                  tension: 0.25,
                  borderWidth: 2.5,
                  pointRadius: 3,
                },
                line("Watch", COLORS[2], d.thresholds[0]),
                line("Warning", COLORS[3], d.thresholds[1]),
                line("Emergency", COLORS[4], d.thresholds[2]),
              ],
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: { legend: { position: "bottom" } },
              scales: { y: { title: { display: true, text: d.unit } } },
            },
          };
          if (chart) chart.destroy();
          chart = new Chart(canvas, cfg);
        });
    }
    select.addEventListener("change", load);
    load();
  }

  return { initMap, initChart };
})();
