USE EvdeAI_Test;
GO

-- Varsa eski tabloları temizleyelim (Sıfırdan net kurmak için)
DROP TABLE IF EXISTS OtomatikSiparisTalepleri;
DROP TABLE IF EXISTS GunlukTuketimGecmisi;
DROP TABLE IF EXISTS YeniStokDurumu;
GO

-- 1. Tüm depoların toplam durumunu ve kritik stok sınırını tutan tablo
CREATE TABLE YeniStokDurumu (
    MalzemeKodu NVARCHAR(50) PRIMARY KEY,
    MalzemeAdi NVARCHAR(100),
    ToplamMevcutStok INT, -- Tüm depoların toplamı
    ToplamKritikStok INT  -- Sistemin alarm vermesi gereken konsolide sınır
);

-- 2. YAPAY ZEKANIN TAHMİN YAPMASINI SAĞLAYACAK TÜKETİM GEÇMİŞİ
-- AI bu tabloya bakarak günlük ortalama tüketim trendini (hızını) hesaplayacak.
CREATE TABLE GunlukTuketimGecmisi (
    Tarih DATE,
    MalzemeKodu NVARCHAR(50),
    TuketilenMiktar INT
);

-- 3. AI TARAFIYDAN OTOMATİK OLUŞTURULACAK SİPARİŞ/TALEP TABLOSU
CREATE TABLE OtomatikSiparisTalepleri (
    TalepID INT PRIMARY KEY IDENTITY(1,1),
    MalzemeKodu NVARCHAR(50),
    TalepMiktari INT,
    OlusturmaTarihi DATETIME DEFAULT GETDATE(),
    Durum NVARCHAR(30) DEFAULT 'AI Tarafından Oluşturuldu'
);
GO

-- TEST VERİLERİNİ YÜKLEME
-- Senaryo: 'YRN-NE30-1' kodlu iplikten toplamda 12.000 kg var. Kritik sınır 5.000 kg.
INSERT INTO YeniStokDurumu VALUES ('YRN-NE30-1', 'Ne 30/1 Penye Pamuk İpliği', 12000, 5000);

-- Son 5 günün tüketim geçmişi (Günde ortalama 1.200 - 1.500 kg arası tüketiliyor)
INSERT INTO GunlukTuketimGecmisi VALUES 
('2026-06-01', 'YRN-NE30-1', 1300),
('2026-06-02', 'YRN-NE30-1', 1450),
('2026-06-03', 'YRN-NE30-1', 1200),
('2026-06-04', 'YRN-NE30-1', 1500),
('2026-06-05', 'YRN-NE30-1', 1350);
GO