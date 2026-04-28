import os
import uuid
import subprocess
from datetime import datetime

from django.shortcuts import render
from django.http import FileResponse, HttpResponseBadRequest
from django.conf import settings

from .forms import PDFUploadForm
from .mongo import processed_files

from pdf2docx import Converter
from pypdf import PdfReader, PdfWriter



# ---------------- HELPER FUNCTIONS ----------------

def ensure_media_dir():
    os.makedirs(settings.MEDIA_ROOT, exist_ok=True)


def save_uploaded_file(uploaded_file):
    ensure_media_dir()
    filename = f"{uuid.uuid4().hex}_{uploaded_file.name}"
    save_path = os.path.join(settings.MEDIA_ROOT, filename)

    with open(save_path, 'wb+') as dest:
        for chunk in uploaded_file.chunks():
            dest.write(chunk)

    return save_path, filename


def save_to_mongo(original, result, action, osize, rsize):
    processed_files.insert_one({
        "original_filename": original,
        "result_filename": result,
        "action": action,
        "original_size": osize,
        "result_size": rsize,
        "timestamp": datetime.now()
    })


# ---------------- VIEWS ----------------

def index(request):
    form = PDFUploadForm()
    return render(request, 'converter/index.html', {'form': form})


# -------- PDF → WORD --------
def convert_pdf_to_docx(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST required')

    form = PDFUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        return HttpResponseBadRequest('Invalid form')

    uploaded = request.FILES['file']

    if not uploaded.name.lower().endswith('.pdf'):
        return HttpResponseBadRequest("Upload PDF only.")

    in_path, in_filename = save_uploaded_file(uploaded)
    out_filename = in_filename.rsplit('.', 1)[0] + '.docx'
    out_path = os.path.join(settings.MEDIA_ROOT, out_filename)

    try:
        cv = Converter(in_path)
        cv.convert(out_path)
        cv.close()
    except Exception as e:
        return HttpResponseBadRequest(f'Conversion failed: {e}')

    save_to_mongo(
        in_filename, out_filename, "convert",
        os.path.getsize(in_path), os.path.getsize(out_path)
    )

    return FileResponse(open(out_path, 'rb'), as_attachment=True, filename=out_filename)


# -------- COMPRESS PDF --------
def compress_pdf(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST required')

    form = PDFUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        return HttpResponseBadRequest('Invalid form')

    uploaded = request.FILES['file']

    if not uploaded.name.lower().endswith('.pdf'):
        return HttpResponseBadRequest("Upload PDF only.")

    preset = form.cleaned_data.get('quality') or 'screen'
    in_path, in_filename = save_uploaded_file(uploaded)
    out_filename = in_filename.rsplit('.', 1)[0] + '_compressed.pdf'
    out_path = os.path.join(settings.MEDIA_ROOT, out_filename)

    try:
        with pikepdf.open(in_path) as pdf:
            pdf.save(out_path, linearize=True)
    except Exception:
        gs_preset = {
            'screen': '/screen',
            'ebook': '/ebook',
            'printer': '/printer'
        }.get(preset, '/screen')

        subprocess.run([
            'gs', '-sDEVICE=pdfwrite',
            '-dCompatibilityLevel=1.4',
            f'-dPDFSETTINGS={gs_preset}',
            '-dNOPAUSE', '-dQUIET', '-dBATCH',
            f'-sOutputFile={out_path}', in_path
        ], check=True)

    save_to_mongo(
        in_filename, out_filename, "compress",
        os.path.getsize(in_path), os.path.getsize(out_path)
    )

    return FileResponse(open(out_path, 'rb'), as_attachment=True, filename=out_filename)


# -------- ROTATE PDF --------
def rotate_pdf(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST required')

    form = PDFUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        return HttpResponseBadRequest('Invalid form')

    uploaded = request.FILES['file']

    if not uploaded.name.lower().endswith('.pdf'):
        return HttpResponseBadRequest("Upload PDF only.")

    angle = int(form.cleaned_data.get('rotation_angle') or 90)

    in_path, in_filename = save_uploaded_file(uploaded)
    out_filename = in_filename.rsplit('.', 1)[0] + f'_rotated_{angle}.pdf'
    out_path = os.path.join(settings.MEDIA_ROOT, out_filename)

    reader = PdfReader(in_path)
    if reader.is_encrypted:
        reader.decrypt("")

    writer = PdfWriter()
    for page in reader.pages:
        page.rotate(angle)
        writer.add_page(page)

    with open(out_path, 'wb') as f:
        writer.write(f)

    save_to_mongo(
        in_filename, out_filename, "rotate",
        os.path.getsize(in_path), os.path.getsize(out_path)
    )

    return FileResponse(open(out_path, 'rb'), as_attachment=True, filename=out_filename)


# -------- PPT → PDF --------
def ppt_to_pdf(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST required')

    uploaded = request.FILES.get('file')

    if not uploaded or not uploaded.name.lower().endswith(('.ppt', '.pptx')):
        return HttpResponseBadRequest("Upload PPT/PPTX file only.")

    in_path, in_filename = save_uploaded_file(uploaded)
    out_filename = in_filename.rsplit('.', 1)[0] + '.pdf'
    out_path = os.path.join(settings.MEDIA_ROOT, out_filename)

    try:
        subprocess.run([
            'soffice', '--headless',
            '--convert-to', 'pdf',
            '--outdir', settings.MEDIA_ROOT,
            in_path
        ], check=True)
    except Exception as e:
        return HttpResponseBadRequest(f'Conversion failed: {e}')

    save_to_mongo(
        in_filename, out_filename, "ppt_to_pdf",
        os.path.getsize(in_path), os.path.getsize(out_path)
    )

    return FileResponse(open(out_path, 'rb'), as_attachment=True, filename=out_filename)


# -------- EXCEL → PDF --------
def excel_to_pdf(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST required')

    uploaded = request.FILES.get('file')

    if not uploaded or not uploaded.name.lower().endswith(('.xls', '.xlsx')):
        return HttpResponseBadRequest("Upload Excel file only.")

    in_path, in_filename = save_uploaded_file(uploaded)
    out_filename = in_filename.rsplit('.', 1)[0] + '.pdf'
    out_path = os.path.join(settings.MEDIA_ROOT, out_filename)

    try:
        subprocess.run([
            r"C:\Program Files\LibreOffice\program\soffice.exe",
            '--convert-to', 'pdf',
            '--outdir', settings.MEDIA_ROOT,
            in_path
        ], check=True)
    except Exception as e:
        return HttpResponseBadRequest(f'Conversion failed: {e}')

    save_to_mongo(
        in_filename, out_filename, "excel_to_pdf",
        os.path.getsize(in_path), os.path.getsize(out_path)
    )

    return FileResponse(open(out_path, 'rb'), as_attachment=True, filename=out_filename)


# -------- HISTORY --------
def history(request):
    items = processed_files.find().sort("timestamp", -1).limit(50)
    return render(request, 'converter/history.html', {'items': items})