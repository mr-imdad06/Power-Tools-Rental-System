from django.contrib import admin

# Register your models here.
# pyrefly: ignore [missing-import]
from .models import Equipment, Booking, Payment, ContactMessage


admin.site.register(Equipment)
admin.site.register(Booking)
admin.site.register(Payment)
admin.site.register(ContactMessage)