# -*- coding: utf-8 -*-
import pandas as pd
import pyodbc

def guvenli_int(deger):
    """Veriyi güvenli bir şekilde tam sayıya (int) çevirir."""
    if pd.isna(deger):
        return None
    try:
        temiz_deger = str(deger).strip()
        return int(float(temiz_deger))
    except (ValueError, TypeError):
        return None

# ==============================================================================
# 1. EXCEL DOSYASI VE SAYFA AYARLARI
# ==============================================================================
excel_yolu = r"C:\Users\00emr\OneDrive\Masaüstü\EskiTablolar\İplikÖzet.xlsm" 
sayfa_adi = "Özet-Genel" 

print("İplik Özet verileri okunuyor...")

# İlk 3 satırı atlayarak temiz kolon başlıklarına ulaşıyoruz
df_excel = pd.read_excel(excel_yolu, sheet_name=sayfa_adi, engine='openpyxl', skiprows=3)

# Excel'deki kolon isimlerinin başındaki ve sonundaki gizli boşlukları temizliyoruz
df_excel.columns = df_excel.columns.str.strip()

# ==============================================================================
# 2. KOLON EŞLEME (MAPPING) ALANI
# ==============================================================================
# Sol taraf: SQL'deki Kolon Adı  |  Sağ taraf: Excel'deki En Son Netleşen Kolon Adı
kolon_esleme = {
    'Dokuma': 'Dokuma',
    'Orme': 'Örme',
    'Cozgu': 'Çözgü',
    'Tur': 'Tür',
    'MATERIAL': 'MATERIAL',
    'Isim': 'İsim',
    'KisaKod': 'KısaKod',
    'FLMIPTEORIKNO2': 'FLMIPTEORIKNO2',
    'FLMIPTEORIKNO': 'FLMIPTEORIKNO',
    'FINUMARABIRIMI': 'FINUMARABIRIMI',
    'Denye': 'Denye',
    'FILAMENTSAYISI': 'FILAMENTSAYISI',
    'FLMIPKESIT': 'FLMIPKESIT',
    'FLMIPPARLAKLIK': 'FLMIPPARLAKLIK',
    'FLMIPYELAFCINSI': 'FLMIPELYAFCINSI', 
    'FLMIPKARISIMORANI': 'FLMIPKARISIMORANI',
    'FLMIPURETIMTEKNIK': 'FLMIPURETIMTEKNIK',
    'FLMIPPUNTADURUMU': 'FLMIPPUNTADURUMU',
    'FLMIPTEKKATBUKUMYON': 'FLMIPTEKKATBUKUMYON',
    'FLMIPCIFTKATBUKUMYON': 'FLMIPCIFTKATBUKUMYON',
    'FLMIPIPLIKOZELLIK': 'FLMIPIPLIKOZELLIK',
    'FLMIPBOYAMATEKNIK': 'FLMIPBOYAMATEKNIK',
    'KEELYAFNOVEBIRIM': 'KEELYAFNOVEBIRIM',
    'K1': 'K1',
    'K2': 'K2',
    'K3': 'K3',
    'K1_R': 'K1-R',          # 'K1-R' olarak güncellendi
    'K2_R': 'K2-R',
    'K3_R': 'K3-R',
    'Sutun': 'Sütun1',        # 'Sütun1' olarak güncellendi
    'BlokeDurumu': 'BlokeDurumu' # 'BlokeDurumu' olarak güncellendi
}

# ------------------------------------------------------------------------------
# HATA ÖNLEYİCİ KONTROL
# ------------------------------------------------------------------------------
excel_mevcut_kolonlar = list(df_excel.columns)
eksik_kolonlar = [kolon for kolon in kolon_esleme.values() if kolon not in excel_mevcut_kolonlar]

if eksik_kolonlar:
    print("\n[HATA] Excel dosyasında bazı kolonlar bulunamadı!")
    print("Bulunamayan Kolonlar:", eksik_kolonlar)
    exit()

# Filtreleme ve kolon isimlerini SQL formatına çevirme
excel_secilecek_kolonlar = list(kolon_esleme.values())
df_filtrelenmis = df_excel[excel_secilecek_kolonlar].copy()
df_filtrelenmis.columns = list(kolon_esleme.keys())

# ==============================================================================
# 3. SQL SERVER BAĞLANTI VE GÜVENLİ YÜKLEME
# ==============================================================================
server = r'EMRE\SQLEXPRESS'
database = 'EmreÖzet' 

conn_str = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

try:
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    
    kolonlar_str = ", ".join(df_filtrelenmis.columns)
    soru_isaretleri = ", ".join(["?"] * len(df_filtrelenmis.columns))
    query = f"INSERT INTO IplikOzetGenel ({kolonlar_str}) VALUES ({soru_isaretleri})"
    
    print("\nVerileriniz analiz ediliyor ve SQL Server'a aktarılıyor...")
    
    for index, row in df_filtrelenmis.iterrows():
        row_data = [
            guvenli_int(row['Dokuma']),
            guvenli_int(row['Orme']),
            guvenli_int(row['Cozgu']),
            None if pd.isna(row['Tur']) else str(row['Tur']).strip(),
            None if pd.isna(row['MATERIAL']) else str(row['MATERIAL']).strip(),
            None if pd.isna(row['Isim']) else str(row['Isim']).strip(),
            None if pd.isna(row['KisaKod']) else str(row['KisaKod']).strip(),
            None if pd.isna(row['FLMIPTEORIKNO2']) else str(row['FLMIPTEORIKNO2']).strip(),
            guvenli_int(row['FLMIPTEORIKNO']),
            None if pd.isna(row['FINUMARABIRIMI']) else str(row['FINUMARABIRIMI']).strip(),
            guvenli_int(row['Denye']),
            None if pd.isna(row['FILAMENTSAYISI']) else str(row['FILAMENTSAYISI']).strip(),
            None if pd.isna(row['FLMIPKESIT']) else str(row['FLMIPKESIT']).strip(),
            None if pd.isna(row['FLMIPPARLAKLIK']) else str(row['FLMIPPARLAKLIK']).strip(),
            None if pd.isna(row['FLMIPYELAFCINSI']) else str(row['FLMIPYELAFCINSI']).strip(),
            None if pd.isna(row['FLMIPKARISIMORANI']) else str(row['FLMIPKARISIMORANI']).strip(),
            None if pd.isna(row['FLMIPURETIMTEKNIK']) else str(row['FLMIPURETIMTEKNIK']).strip(),
            None if pd.isna(row['FLMIPPUNTADURUMU']) else str(row['FLMIPPUNTADURUMU']).strip(),
            None if pd.isna(row['FLMIPTEKKATBUKUMYON']) else str(row['FLMIPTEKKATBUKUMYON']).strip(),
            None if pd.isna(row['FLMIPCIFTKATBUKUMYON']) else str(row['FLMIPCIFTKATBUKUMYON']).strip(),
            None if pd.isna(row['FLMIPIPLIKOZELLIK']) else str(row['FLMIPIPLIKOZELLIK']).strip(),
            None if pd.isna(row['FLMIPBOYAMATEKNIK']) else str(row['FLMIPBOYAMATEKNIK']).strip(),
            None if pd.isna(row['KEELYAFNOVEBIRIM']) else str(row['KEELYAFNOVEBIRIM']).strip(),
            guvenli_int(row['K1']),
            guvenli_int(row['K2']),
            guvenli_int(row['K3']),
            guvenli_int(row['K1_R']), 
            guvenli_int(row['K2_R']),
            guvenli_int(row['K3_R']),
            None if pd.isna(row['Sutun']) else str(row['Sutun']).strip(),
            None if pd.isna(row['BlokeDurumu']) else str(row['BlokeDurumu']).strip()
        ]
        
        cursor.execute(query, row_data)
        
    conn.commit()
    print(f"\nBaşarılı! Toplam {len(df_filtrelenmis)} satır temiz veri 'IplikOzetGenel' tablosuna yüklendi.")

except Exception as e:
    print("\nHata Oluştu:", e)

finally:
    if 'conn' in locals():
        cursor.close()
        conn.close()