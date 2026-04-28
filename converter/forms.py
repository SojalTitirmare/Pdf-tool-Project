from django import forms

class PDFUploadForm(forms.Form):
    file = forms.FileField(label='Select a PDF file', widget=forms.ClearableFileInput)
    rotation_angle = forms.ChoiceField(
        choices=[('90','90'),('180','180'),('270','270')],
        required=False,
        label='Rotation (degrees)'
    )
    # quality preset for compression (string)
    quality = forms.ChoiceField(
        choices=[('screen','screen (small)'),('ebook','ebook'),('printer','printer')],
        required=False,
        label='Compression preset (Ghostscript)'
    )
