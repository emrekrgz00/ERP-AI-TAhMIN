use EmreÖzet

SELECT * FROM IplikOzetGenel
/*
İlk olarak SQL Server Management Studio (SSMS) açın ve aşağıdaki kod bloklarını sırasıyla çalıştırın. 
Bu kod hem tabloları kuracak, hem yapay zekanın öğrenmesi için geçmişe dönük bolca simüle veri (50 satır) üretecek, 
hem de daha önce konuştuğumuz Dinamik Performans View yapısını hazırlayacak.
*/

/* Veri tabanı oluşturuldu, 
Tablolar oluşturulacak ve sahte veri insertlenecek,
Sistemin dinamik kalması için View'dan beslenecek
*/

/* Veritabanını Oluşturma */ 
CREATE DATABASE EvdeAI;
GO
USE EvdeAI;
GO
-- Database isim değişkliği
ALTER DATABASE EvdeAI
MODIFY NAME = EvdeAI_Test;

USE EvdeAI_Test;
GO

/* Tablo Oluşturma*/
CREATE TABLE Tedarikciler (
    TedarikciID INT PRIMARY KEY IDENTITY(1,1),
    TedarikciAdi NVARCHAR(100)
);


CREATE TABLE Malzemeler (
    MalzemeID INT PRIMARY KEY IDENTITY(1,1),
    MalzemeAdi NVARCHAR(100)
);

CREATE TABLE SatinalmaSiparisleri (
    SiparisID INT PRIMARY KEY IDENTITY(1,1),
    TedarikciID INT FOREIGN KEY REFERENCES Tedarikciler(TedarikciID),
    MalzemeID INT FOREIGN KEY REFERENCES Malzemeler(MalzemeID),
    Miktar INT,
    SiparisTarihi DATE,
    TerminTarihi DATE,
    Durum NVARCHAR(20) -- 'Tamamlandı' veya 'Açık'
);

CREATE TABLE Teslimatlar (
    TeslimatID INT PRIMARY KEY IDENTITY(1,1),
    SiparisID INT FOREIGN KEY REFERENCES SatinalmaSiparisleri(SiparisID),
    FiiliTeslimTarihi DATE,
    TeslimMiktarı INT
);
GO

/* Temel Veriler */
INSERT INTO Tedarikciler VALUES ('Güven Lojistik'), ('Riskli Tekstil Ltd');
INSERT INTO Malzemeler VALUES ('Ne 30/1 Pamuk İpliği');
GO

/* Geçmiş Veri*/
/*Tedarikçi Güven hep zamanında getiriyor, 'Riskli Tekstil' miktar arttıkça gecikmeler yaşanıyor.*/

DECLARE @i INT = 1;
WHILE @i <= 25
BEGIN
    -- Güven Lojistik Siparişleri (TedarikciID = 1): Zamanında teslim (10 gün süre)
    INSERT INTO SatinalmaSiparisleri VALUES (1, 1, 5000 + (@i * 100), '2026-01-01', '2026-01-11', 'Tamamlandı');
    INSERT INTO Teslimatlar VALUES (@@IDENTITY, '2026-01-11', 5000 + (@i * 100));

    -- Riskli Tekstil Siparişleri (TedarikciID = 2): 5 gün Gecikmeli teslim
    INSERT INTO SatinalmaSiparisleri VALUES (2, 1, 10000 + (@i * 200), '2026-01-01', '2026-01-11', 'Tamamlandı');
    INSERT INTO Teslimatlar VALUES (@@IDENTITY, '2026-01-16', 10000 + (@i * 200)); -- Gecikti!

    SET @i = @i + 1;
END;
GO

-- 5. DİNAMİK PERFORMANS VIEW OLUŞTURMA
CREATE VIEW View_TedarikciPerformans AS
SELECT 
    t.TedarikciID,
    AVG(CASE WHEN tsl.FiiliTeslimTarihi <= s.TerminTarihi THEN 100.0 ELSE 0.0 END) / 100.0 AS DinamikGuvenilirlikSkoru
FROM Tedarikciler t
JOIN SatinalmaSiparisleri s ON t.TedarikciID = s.TedarikciID
JOIN Teslimatlar tsl ON s.SiparisID = tsl.SiparisID
WHERE s.Durum = 'Tamamlandı'
GROUP BY t.TedarikciID;
GO

SELECT * FROM View_TedarikciPerformans

-- 6. ŞİMDİ DENEME YAPACAĞIMIZ AÇIK (YOLDAKİ) SİPARİŞLERİ EKLİYORUZ
-- Yapay zeka bu iki siparişi inceleyip Riskli Tekstil olana alarm üretecek.
--INSERT INTO SatinalmaSiparisleri VALUES (1, 1, 6000, '2026-06-01', '2026-06-11', 'Açık');
--INSERT INTO SatinalmaSiparisleri VALUES (2, 1, 15000, '2026-06-01', '2026-06-11', 'Açık');
INSERT INTO SatinalmaSiparisleri VALUES (2, 1, 3000, '2026-06-01', '2026-06-11', 'Açık');
GO

    SELECT s.Miktar, s.SiparisTarihi, s.TerminTarihi,
	DATEDIFF(day, s.SiparisTarihi, s.TerminTarihi) AS VerilenTerminSuresi,
           v.DinamikGuvenilirlikSkoru AS GuvenilirlikSkoru,
           CASE WHEN tsl.FiiliTeslimTarihi > s.TerminTarihi THEN 1 ELSE 0 END AS GeciktiMi
    FROM SatinalmaSiparisleri s
    JOIN View_TedarikciPerformans v ON s.TedarikciID = v.TedarikciID
    JOIN Teslimatlar tsl ON s.SiparisID = tsl.SiparisID
    WHERE s.Durum = 'Tamamlandı'