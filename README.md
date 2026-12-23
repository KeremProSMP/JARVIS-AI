# JARVIS — Rex Studios

Türkçe konuşma arayüzlü Windows masaüstü yapay zekâ asistanı.

## Özellikler
- Koyu temalı sohbet arayüzü
- OpenAI uyumlu API üzerinden hazır yapay zekâ modeli
- Türkçe mikrofonla konuşma ve isteğe bağlı sesli yanıt
- Not Defteri, Hesap Makinesi, Paint, Dosya Gezgini, YouTube ve Google açma
- GitHub Actions ile Windows kurulum EXE'si derleme

## İlk kullanım
Uygulamada Ayarlar bölümüne girip API adresini, model adını ve API anahtarını yaz. Varsayılan adres https://api.openai.com/v1, varsayılan model gpt-4o-mini şeklindedir. Kullandığın servis sağlayıcının desteklediği model ve adresi girmelisin.

API anahtarı Windows uygulama ayarlarında saklanır, GitHub deposuna eklenmez. Bu proje kendiliğinden ücretsiz API kredisi sağlamaz. Sağlayıcının ücret ve kullanım koşullarını kontrol et.

## Güvenlik
JARVIS yalnızca uygulama içinde tanımlanmış güvenli temel uygulamaları ve web sitelerini açar. Rastgele terminal komutu çalıştırma, dosya silme veya program kaldırma özelliği yoktur.

Mikrofonla konuşma internet bağlantısı ve Windows mikrofon izni gerektirir. Sesli yanıt için Windows'ta Türkçe konuşma sesi yüklü olmalıdır.

## Yerel geliştirme
Python 3.11 önerilir. PowerShell:
- py -3.11 -m venv .venv
- .\.venv\Scripts\Activate.ps1
- python -m pip install -r requirements.txt
- python app.py

## Kurulum EXE'si
GitHub Actions sekmesindeki JARVIS Windows Installer iş akışı otomatik çalışır. Başarılı çalışmada JARVIS-Windows-Installer artifact'i oluşur. ZIP içindeki JARVIS-Setup.exe kurulum dosyasıdır.
