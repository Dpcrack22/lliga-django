# lliga/management/commands/crear_lliga.py
from django.core.management.base import BaseCommand
from faker import Faker
from random import randint, choice
from datetime import time
from lliga.models import Lliga, Equip, Jugador, Partit, Event

faker = Faker(["es_CA", "es_ES"])

class Command(BaseCommand):
    help = 'Crea una lliga amb equips, jugadors, partits i events (gols)'

    def add_arguments(self, parser):
        parser.add_argument('titol_lliga', nargs=1, type=str)

    def handle(self, *args, **options):
        titol_lliga = options['titol_lliga'][0]
        if Lliga.objects.filter(nom=titol_lliga).exists():
            self.stdout.write(self.style.WARNING(
                f"Aquesta lliga ja està creada. Posa un altre nom."
            ))
            return

        self.stdout.write(self.style.SUCCESS(f"Creem la nova lliga: {titol_lliga}"))
        lliga = Lliga.objects.create(nom=titol_lliga)

        # Crear equips
        self.stdout.write("Creem equips...")
        prefixos = ["RCD", "Athletic", "", "Deportivo", "Unión Deportiva"]
        equips = []
        for _ in range(50):
            ciutat = faker.city()
            prefix = choice(prefixos)
            if prefix:
                prefix += " "
            nom_equip = f"{prefix}{ciutat}"
            equip = Equip.objects.create(nom=nom_equip, ciutat=ciutat, lliga=lliga)
            equips.append(equip)
            self.stdout.write(f"  Equip creat: {nom_equip}")

            # Crear jugadors
            for _ in range(25):
                jugador_nom = faker.name()
                dorsal = randint(1, 99)
                Jugador.objects.create(
                    nom=jugador_nom,
                    posicio="jugador",
                    equip=equip,
                    dorsal=dorsal
                )

        # Crear partits i gols
        self.stdout.write("Creem partits i gols...")
        for local in equips:
            for visitant in equips:
                if local == visitant:
                    continue
                partit = Partit.objects.create(local=local, visitant=visitant, lliga=lliga)

                # Goles aleatorios del local
                gols_local = randint(0, 5)
                for _ in range(gols_local):
                    jugador_local = choice(local.jugadors.all())  # <-- CORREGIDO
                    minut = randint(0, 90)
                    Event.objects.create(
                        partit=partit,
                        tipus=Event.EventType.GOL,
                        equip=local,
                        jugador=jugador_local,
                        temps=time(hour=0, minute=min(minut, 59), second=0)
                    )

                # Goles aleatorios del visitante
                gols_visitant = randint(0, 5)
                for _ in range(gols_visitant):
                    jugador_visitant = choice(visitant.jugadors.all())  # <-- CORREGIDO
                    minut = randint(0, 90)
                    Event.objects.create(
                        partit=partit,
                        tipus=Event.EventType.GOL,
                        equip=visitant,
                        jugador=jugador_visitant,
                        temps=time(hour=0, minute=min(minut, 59), second=0)
                    )

        self.stdout.write(self.style.SUCCESS(f"Lliga '{titol_lliga}' creada amb equips, jugadors, partits i gols!"))
