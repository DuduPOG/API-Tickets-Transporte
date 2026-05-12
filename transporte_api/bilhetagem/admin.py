from django.contrib import admin
from bilhetagem.models import Municipio, Usuario, TipoTicket, Ticket, Transporte, EmpresaTransporte, Validacao, Validador

# Register your models here.

admin.site.register(Municipio)
admin.site.register(Usuario)
admin.site.register(TipoTicket)
admin.site.register(Ticket)
admin.site.register(Transporte)
admin.site.register(EmpresaTransporte)
admin.site.register(Validacao)
admin.site.register(Validador)