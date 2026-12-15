"""
Türkçe karakter destekli örnek PDF üretir (data/ornek_akademik_rapor.pdf).

Neden ayrı bir script?
PyMuPDF'in varsayılan fontu ı, ğ, ş gibi Türkçe harfleri içermez. Bu yüzden
sistemdeki Arial fontunu PDF'e gömüyoruz. Böylece PDF'ten metin okurken
Türkçe karakterler bozulmaz.

Çalıştırma:  python scripts/olustur_ornek_pdf.py
"""

from pathlib import Path
import pymupdf

FONT_YOLU = Path(r"C:\Windows\Fonts\arial.ttf")
CIKTI = Path(__file__).resolve().parent.parent / "data" / "ornek_akademik_rapor.pdf"

SAYFALAR = [
    [
        ("TÜRKİYE BİLİŞİM AKADEMİSİ - ARAŞTIRMA RAPORU", 16),
        ("Bölüm 1: Doğal Dil İşleme ve Doküman Analizi", 13),
        (
            "Doğal Dil İşleme (NLP), insan dilinin bilgisayarlar tarafından "
            "anlaşılmasını sağlayan yapay zeka alt dalıdır. Modern sistemlerde "
            "metinler token adı verilen alt birimlere ayrılır.",
            10,
        ),
        ("Bölüm 2: Metin Parçalama (Chunking) Stratejileri", 13),
        (
            "Dokümanların tek parça halinde LLM modellerine verilmesi maliyetlidir "
            "ve modelin bağlam penceresini aşabilir. Bu nedenle metinler 500-1000 "
            "karakterlik parçalara bölünür. Parçalar arasında 50-100 karakterlik "
            "örtüşme (overlap) bırakılması bağlam kaybını önler.",
            10,
        ),
    ],
    [
        ("Bölüm 3: Kaynak Gösterimi ve Güvenilirlik", 13),
        (
            "Bir RAG sisteminin en ayırt edici özelliği, cevabı hangi dosyadan ve "
            "hangi sayfadan aldığını şeffaf bir şekilde gösterebilmesidir. Bu "
            "sayede kullanıcı doğruluğu teyit edebilir.",
            10,
        ),
        ("Bölüm 4: Başarı Metrikleri", 13),
        (
            "Sistemin başarısı; retrieval doğruluğu, cevap sadakati (faithfulness) "
            "ve hallucination oranı ile ölçülür. Başarılı bir RAG modelinde uydurma "
            "cevap oranının sıfıra yakın olması hedeflenir.",
            10,
        ),
    ],
]


def main() -> None:
    if not FONT_YOLU.exists():
        raise SystemExit(f"Font bulunamadı: {FONT_YOLU}")

    pdf = pymupdf.open()
    for sayfa_icerigi in SAYFALAR:
        sayfa = pdf.new_page()
        sayfa.insert_font(fontname="arial", fontfile=str(FONT_YOLU))
        y = 60
        for metin, boyut in sayfa_icerigi:
            # Her blok için kutu yüksekliği: satır sayısına göre yaklaşık hesap
            satir = max(1, len(metin) // 85 + 1)
            yukseklik = satir * (boyut + 6) + 8
            kutu = pymupdf.Rect(50, y, 545, y + yukseklik)
            sayfa.insert_textbox(kutu, metin, fontname="arial", fontsize=boyut)
            y += yukseklik + 10

    CIKTI.parent.mkdir(exist_ok=True)
    pdf.save(CIKTI)
    pdf.close()
    print(f"PDF oluşturuldu: {CIKTI}")


if __name__ == "__main__":
    main()
