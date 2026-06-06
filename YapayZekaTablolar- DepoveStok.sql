--- Depo ve kritik stok Test çalışması
USE EvdeAI_Test;
GO

-- Önceki testten kalan tablolarla karışmaması için yeni tablolar ekliyoruz
CREATE TABLE Depolar (
    DepoID INT PRIMARY KEY IDENTITY(1,1),
    DepoAdi NVARCHAR(100)
);

CREATE TABLE StokDurumu (
    StokID INT PRIMARY KEY IDENTITY(1,1),
    DepoID INT FOREIGN KEY REFERENCES Depolar(DepoID),
    MalzemeKodu NVARCHAR(50), -- Örn: 'YRN-NE30-1', 'YRN-NE40-1'
    MalzemeAdi NVARCHAR(100),
    MevcutStok INT,
    SabitKritikStok INT -- Klasik ERP'nin statik sınırı
);
GO

-- 1. DEPO VERİLERİ
INSERT INTO Depolar VALUES ('Merkez Hammadde Deposu'), ('Fabrika 1 Üretim Deposu'), ('Boyahane Sevk Deposu');

-- 2. İPLİK MALZEMELERİ VE STOK DURUMLARI (20-30 malzemeyi simüle eden örnekler)
-- Bazı stokları bilerek kritik sınırın altında bırakıyoruz ki AI alarm üretsin.
INSERT INTO StokDurumu VALUES 
(1, 'YRN-NE30-1', 'Ne 30/1 Penye Pamuk İpliği', 4500, 5000),  -- Kritik Altında (Merkez)
(1, 'YRN-NE40-1', 'Ne 40/1 Penye Pamuk İpliği', 12000, 4000), -- Güvenli
(2, 'YRN-NE30-1', 'Ne 30/1 Penye Pamuk İpliği', 800, 1000),   -- Kritik Altında (Fabrika 1)
(2, 'YRN-MEL-20', 'Ne 20/1 Melanj İpliği', 3500, 3000),       -- Güvenli
(3, 'YRN-NE30-1', 'Ne 30/1 Penye Pamuk İpliği', 7000, 2000),  -- Güvenli
(3, 'YRN-POLY-75', '75 Denye Polyester İplik', 450, 1000);    -- Kritik Altında (Boyahane)
GO

SELECT * FROM Depolar
SELECT * FROM StokDurumu