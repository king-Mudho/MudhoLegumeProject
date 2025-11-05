from django.contrib import admin
from .models import Disease, Prevention, Pesticide

admin.site.register(Disease)
admin.site.register(Prevention)
admin.site.register(Pesticide)
