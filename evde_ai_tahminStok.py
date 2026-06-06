import pyodbc
import pandas as pd
from datetime import datetime, timedelta

conn_str = (
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=EMRE\\SQLEXPRESS;"
    "Database=EvdeAI_Test;"
    "Trusted_Connection=yes;"
)

def gelecek_tahmin_ve_siparis_motoru():
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    
    # 1. Güncel Stok Durumlarını Al
    query_stok = "SELECT MalzemeKodu, MalzemeAdi, ToplamMevcutStok, ToplamKritikStok FROM YeniStokDurumu"
    df_stok = pd.read_sql(query_stok, conn)
    
    print("==========================================================")
    print("🔮 AI İLERİ YÖNLÜ STOK ÖNGÖRÜ VE OTOMATİK SİPARİŞ MOTORU")
    print("==========================================================\n")
    
    bugun = datetime.now().date()
    
    for _, row in df_stok.iterrows():
        kod = row['MalzemeKodu']
        mevcut = row['ToplamMevcutStok']
        kritik = row['ToplamKritikStok']
        
        # 2. Bu malzemeye ait geçmiş tüketim hızını analiz et
        query_tuketim = f"SELECT TuketilenMiktar FROM GunlukTuketimGecmisi WHERE MalzemeKodu = '{kod}'"
        df_tuketim = pd.read_sql(query_tuketim, conn)
        
        if df_tuketim.empty:
            print(f"{kod} için yeterli tüketim geçmişi olmadığından tahmin yapılamadı.")
            continue
            
        # Günlük ortalama tüketim hızını buluyoruz (Basit Regresyon/Trend temeli)
        gunluk_ort_tuketim = df_tuketim['TuketilenMiktar'].mean()
        
        # Kritik stoğa ulaşana kadar güvenle tüketebileceğimiz miktar
        guvenli_stok_miktari = mevcut - kritik
        
        if guvenli_stok_miktari <= 0:
            # Zaten kritik stoğun altındaysa anında sipariş
            kalan_gun = 0
            tahmini_dusis_tarihi = bugun
            print(f"ALARM: {kod} kodlu ipliğin toplam stoğu ZATEN KRİTİK SINIRIN ALTINDA!")
            print(f"Mevcut Toplam: {mevcut} kg | Kritik Sınır: {kritik} kg")
        else:
            # Kritik stoğun altına kaç gün sonra düşeceğini hesapla
            kalan_gun = guvenli_stok_miktari / gunluk_ort_tuketim
            tahmini_dusis_tarihi = bugun + timedelta(days=int(kalan_gun))
            
            print(f"Analiz Raporu -> Ürün: {row['MalzemeAdi']} ({kod})")
            print(f"Günlük Ortalama Tüketim Hızı: {gunluk_ort_tuketim:.1f} kg/gün")
            print(f"Mevcut Toplam Stok: {mevcut} kg | Kritik Sınır: {kritik} kg")
            print(f"ÖNGÖRÜ: Stoklarınız {int(kalan_gun)} gün sonra, yani **{tahmini_dusis_tarihi}** tarihinde kritik sınırın altına düşecek.")
        
        # 3. OTOMATİK SİPARİŞ TETİKLEME MEKANİZMASI
        # Kritik sınıra 5 gün veya daha az süre kaldıysa sistem otomatik sipariş yazar
        if kalan_gun <= 5:
            # Sipariş miktarını dinamik belirleyelim: Kritik sınırı tekrar güvenli seviyeye çıkaracak bir miktar (Örn: 10 günlük tüketim)
            onerilen_siparis = int(gunluk_ort_tuketim * 10)
            
            print(f">> SİSTEME SİPARİŞ DÜŞÜLÜYOR... (Önerilen Miktar: {onerilen_siparis} kg)")
            
            # SQL'e sipariş talebini ekleyelim
            insert_query = """
            INSERT INTO OtomatikSiparisTalepleri (MalzemeKodu, TalepMiktari)
            VALUES (?, ?)
            """
            cursor.execute(insert_query, (kod, onerilen_siparis))
            conn.commit()
            print(f"Sipariş talebi veritabanına başarıyla kaydedildi. (Tablo: OtomatikSiparisTalepleri)\n")
        else:
            print(f"Durum Güvenli: Kritik sınıra düşmeye henüz {int(kalan_gun)} gün var. Sipariş açılmasına gerek yok.\n")
            
    conn.close()

if __name__ == "__main__":
    gelecek_tahmin_ve_siparis_motoru()