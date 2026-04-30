from django.contrib import admin
from .models import Profile, Message, Advice, Article

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role')
    list_filter = ('role',)  # 🔍 Rol bo‘yicha filtr
    search_fields = ('user__username',)  # 🔍 Username bo‘yicha qidirish

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'timestamp')
    search_fields = ('sender__username', 'receiver__username', 'message')
    list_filter = ('timestamp',)  # 📅 Sana bo‘yicha filtr
    ordering = ('-timestamp',)  # 🔃 Yangi xabarlar yuqorida

@admin.register(Advice)
class AdviceAdmin(admin.ModelAdmin):
    list_display = ('title', 'doctor', 'created_at')  # ✅ To‘g‘ri yozildi

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_at')
    search_fields = ('title',)
    ordering = ('-uploaded_at',)
