from django.db import models

class Lliga(models.Model):
    nom = models.CharField(max_length=100)

    def __str__(self):
        return self.nom


class Equip(models.Model):
    nom = models.CharField(max_length=100)
    ciutat = models.CharField(max_length=100)
    lliga = models.ForeignKey(Lliga, on_delete=models.CASCADE, related_name='equips')

    def __str__(self):
        return self.nom


class Jugador(models.Model):
    nom = models.CharField(max_length=100)
    dorsal = models.IntegerField()
    posicio = models.CharField(max_length=50)
    equip = models.ForeignKey(Equip, on_delete=models.CASCADE, related_name='jugadors')

    def __str__(self):
        return f"{self.nom} ({self.equip.nom})"

class Partit(models.Model):

    class Meta:
        unique_together = ["local", "visitant", "lliga"]

    local = models.ForeignKey(
        Equip,
        on_delete=models.CASCADE,
        related_name="partits_local"
    )

    visitant = models.ForeignKey(
        Equip,
        on_delete=models.CASCADE,
        related_name="partits_visitant"
    )

    lliga = models.ForeignKey(Lliga, on_delete=models.CASCADE)

    detalls = models.TextField(null=True, blank=True)

    inici = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.local} - {self.visitant}"

    def gols_local(self):
        return self.event_set.filter(
            tipus=Event.EventType.GOL,
            equip=self.local
        ).count()

    def gols_visitant(self):
        return self.event_set.filter(
            tipus=Event.EventType.GOL,
            equip=self.visitant
        ).count()


class Event(models.Model):

    class EventType(models.TextChoices):
        GOL = "GOL", "Gol"
        AUTOGOL = "AUTOGOL", "Autogol"
        FALTA = "FALTA", "Falta"
        PENALTY = "PENALTY", "Penalty"
        MANS = "MANS", "Mans"
        CESSIO = "CESSIO", "Cessió"
        FORA_DE_JOC = "FORA_DE_JOC", "Fora de joc"
        ASSISTENCIA = "ASSISTENCIA", "Assistència"
        TARGETA_GROGA = "TARGETA_GROGA", "Targeta groga"
        TARGETA_VERMELLA = "TARGETA_VERMELLA", "Targeta vermella"

    partit = models.ForeignKey(Partit, on_delete=models.CASCADE)

    temps = models.TimeField()

    tipus = models.CharField(
        max_length=30,
        choices=EventType.choices
    )

    jugador = models.ForeignKey(
        Jugador,
        null=True,
        on_delete=models.SET_NULL,
        related_name="events_fets"
    )

    equip = models.ForeignKey(
        Equip,
        null=True,
        on_delete=models.SET_NULL
    )

    jugador2 = models.ForeignKey(
        Jugador,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="events_rebuts"
    )

    detalls = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.tipus} - {self.partit}"
# Create your models here.
