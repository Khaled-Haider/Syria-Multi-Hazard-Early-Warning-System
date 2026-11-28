from django.db import models

LEVEL_SLUGS = {1: "normal", 2: "watch", 3: "warning", 4: "emergency"}


class Level(models.IntegerChoices):
    NORMAL = 1, "Normal"
    WATCH = 2, "Watch"
    WARNING = 3, "Warning"
    EMERGENCY = 4, "Emergency"


class Hazard(models.Model):
    code = models.SlugField(unique=True)
    name_en = models.CharField(max_length=100)
    name_ar = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.name_en


class SubHazard(models.Model):
    DIRECTION = [("high", "Higher is worse"), ("low", "Lower is worse")]

    hazard = models.ForeignKey(Hazard, on_delete=models.CASCADE, related_name="subhazards")
    code = models.SlugField(unique=True)
    name_en = models.CharField(max_length=100)
    name_ar = models.CharField(max_length=100, blank=True)
    indicator_name = models.CharField(max_length=100)
    unit = models.CharField(max_length=30, blank=True)
    direction = models.CharField(max_length=4, choices=DIRECTION, default="high")
    # Thresholds for Watch / Warning / Emergency. Calibrate with the technical
    # agencies (Meteorology, Water Resources, Agriculture, Seismology, ...).
    t_watch = models.FloatField()
    t_warning = models.FloatField()
    t_emergency = models.FloatField()
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["hazard__order", "order"]

    def __str__(self):
        return f"{self.hazard.name_en} – {self.name_en}"

    @property
    def thresholds(self):
        return [self.t_watch, self.t_warning, self.t_emergency]

    def classify(self, value):
        from .services.levels import classify
        return classify(value, self.direction, self.thresholds)


class Governorate(models.Model):
    code = models.SlugField(unique=True)
    name_en = models.CharField(max_length=60)
    name_ar = models.CharField(max_length=60, blank=True)
    lat = models.FloatField()
    lon = models.FloatField()

    class Meta:
        ordering = ["name_en"]

    def __str__(self):
        return self.name_en


class Observation(models.Model):
    """One measured/forecast indicator value (rain, SPI, NDVI, magnitude, ...)."""
    subhazard = models.ForeignKey(SubHazard, on_delete=models.CASCADE, related_name="observations")
    governorate = models.ForeignKey(Governorate, on_delete=models.CASCADE, related_name="observations")
    observed_at = models.DateTimeField(db_index=True)
    value = models.FloatField()
    source = models.CharField(max_length=100, blank=True, default="demo")

    class Meta:
        ordering = ["-observed_at"]
        indexes = [models.Index(fields=["subhazard", "governorate", "-observed_at"])]
        constraints = [models.UniqueConstraint(
            fields=["subhazard", "governorate", "observed_at", "source"], name="uniq_observation")]

    def __str__(self):
        return f"{self.subhazard.code} {self.governorate.code} {self.value}"


class Alert(models.Model):
    class Origin(models.TextChoices):
        AUTO = "auto", "Automatic (threshold)"
        MANUAL = "manual", "Issued by forecaster"

    subhazard = models.ForeignKey(SubHazard, on_delete=models.CASCADE, related_name="alerts")
    governorate = models.ForeignKey(Governorate, on_delete=models.CASCADE, related_name="alerts")
    level = models.PositiveSmallIntegerField(choices=Level.choices)
    message = models.CharField(max_length=300)
    issued_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True, help_text="Optional automatic end time")
    origin = models.CharField(max_length=6, choices=Origin.choices, default=Origin.AUTO)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-level", "-issued_at"]
        indexes = [models.Index(fields=["is_active", "level"])]

    def __str__(self):
        return f"{self.get_level_display()}: {self.subhazard.name_en} / {self.governorate.name_en}"

    @property
    def level_slug(self):
        return LEVEL_SLUGS[self.level]
