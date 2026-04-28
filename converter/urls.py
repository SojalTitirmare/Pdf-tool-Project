from django.urls import path
from . import views

app_name = "converter"

urlpatterns = [
    path('', views.index, name='index'),
    path('convert/', views.convert_pdf_to_docx, name='convert'),
    path('compress/', views.compress_pdf, name='compress'),
    path('rotate/', views.rotate_pdf, name='rotate'),
    path('history/', views.history, name='history'),
    path('ppt-to-pdf/', views.ppt_to_pdf, name='ppt_to_pdf'),
    path('excel-to-pdf/', views.excel_to_pdf, name='excel_to_pdf'),
]