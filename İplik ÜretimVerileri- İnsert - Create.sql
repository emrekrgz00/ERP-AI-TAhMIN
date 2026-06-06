-- Eğer daha önce UretimVerileri adında bir tablo varsa temizliyoruz
IF OBJECT_ID('IplikUretimVerileri', 'U') IS NOT NULL
    DROP TABLE UretimVerileri;

-- Yeni tablomuzu tam istediğiniz kriterlerde oluşturuyoruz
CREATE TABLE IplikUretimVerileri (
    Company VARCHAR(50),             -- Metin
    Plant VARCHAR(50),               -- Metin
    Material VARCHAR(100),           -- Metin
    Stext VARCHAR(255),              -- Metin
    Alternum VARCHAR(50),            -- Metin
    AYMOPRNUM VARCHAR(50),           -- Metin
    Workcenter VARCHAR(100),         -- Metin
    Workcenter2 VARCHAR(100),        -- Metin
    Operation VARCHAR(50),           -- Metin
    OperationAciklama VARCHAR(255),  -- Metin
    AYMOPRACIKLAMA VARCHAR(255),     -- Metin
    Hiz DECIMAL(10,2),               -- Sayısal (Ondalıklı sayılar için örn: 5,8 ya da 6)
    IgAdedi INT,                     -- Sayısal (Tam sayı örn: 2448)
    MakineSayisi INT,                -- Sayısal (Tam sayı örn: 20)
    Verim INT,                       -- Sayısal (Tam sayı örn: 85)
    Numara DECIMAL(10,2),            -- Sayısal (Ondalıklı sayı örn: 6,00 ya da 4,00)
    Tür VARCHAR(50)                  -- Metin (Örn: Nm)
);



-- Görseldeki verileri test amaçlı tablomuza ekliyoruz
INSERT INTO IplikUretimVerileri 
(Company, Plant, Material, Stext, Alternum, AYMOPRNUM, Workcenter, Workcenter2, Operation, OperationAciklama, AYMOPRACIKLAMA, Hiz, IgAdedi, MakineSayisi, Verim, Numara, Tür)
VALUES
('1', '1', '108.001.000001', '10511-6 NM AKR SONIL 0,8 MM 900S', '0', 'A000706', 'SONIL', 12345678901234, '10', 'SONIL', 'SONIL-5,8M/DK-%85', 5.8, 2448, 20, 85, 6.00, 'Nm'),
('1', '1', '108.001.000005', '10531-4 NM AKR SONIL 1 MM 850S', '0', 'A000705', 'SONIL', 98765432109876, '10', 'SONIL', 'SONIL-6M/DK-%85', 6.0, 2448, 20, 85, 4.00, 'Nm');



-- Eklenen verileri kontrol ediyoruz
SELECT * FROM IplikUretimVerileri;

-- Tabloyu Silmek
DROP TABLE IplikUretimVerileri;