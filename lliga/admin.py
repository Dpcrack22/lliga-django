from django.contrib import admin
from .models import *

from django.contrib import admin
from .models import Lliga, Equip, Jugador, Partit, Event

class EventInline(admin.TabularInline):
    model = Event
    fields = ["temps", "tipus", "jugador", "equip"]
    ordering = ("temps",)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """
        Restringe los jugadores y equipos que puedes seleccionar en el inline:
        - Solo jugadores de los dos equipos del partido
        - Solo los dos equipos del partido
        """
        if db_field.name == "jugador":
            try:
                partit_id = request.resolver_match.kwargs['object_id']
                partit = Partit.objects.get(id=partit_id)
                # Todos los jugadores de local y visitante
                jugadors_local = partit.local.jugadors.all()
                jugadors_visitant = partit.visitant.jugadors.all()
                jugadors = jugadors_local | jugadors_visitant
                kwargs["queryset"] = Jugador.objects.filter(id__in=jugadors.values_list('id', flat=True))
            except:
                pass  # cuando creas un partido nuevo aún no hay jugadores
        if db_field.name == "equip":
            try:
                partit_id = request.resolver_match.kwargs['object_id']
                partit = Partit.objects.get(id=partit_id)
                kwargs["queryset"] = Equip.objects.filter(id__in=[partit.local.id, partit.visitant.id])
            except:
                pass
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

class PartitAdmin(admin.ModelAdmin):
    search_fields = ["local__nom", "visitant__nom", "lliga__nom"]
    readonly_fields = ["resultat"]
    list_display = ["local", "visitant", "resultat", "lliga", "inici"]
    ordering = ("-inici",)
    inlines = [EventInline]

    def resultat(self, obj):
        gols_local = obj.event_set.filter(
            tipus=Event.EventType.GOL,
            equip=obj.local
        ).count()
        gols_visit = obj.event_set.filter(
            tipus=Event.EventType.GOL,
            equip=obj.visitant
        ).count()
        return "{} - {}".format(gols_local, gols_visit)


admin.site.register(Lliga)
admin.site.register(Equip)
admin.site.register(Jugador)
admin.site.register(Partit, PartitAdmin)
admin.site.register(Event)
# Register your models here.
