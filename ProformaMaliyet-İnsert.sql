-- Eğer daha önce aynı isimde bir tablo varsa temizliyoruz
IF OBJECT_ID('ProformaMaliyet', 'U') IS NOT NULL
    DROP TABLE ProformaMaliyet;

-- Yeni tablomuzu oluşturuyoruz
CREATE TABLE ProformaMaliyet (
    IsMerkezi VARCHAR(100),          -- Metin (Örn: FANTAZI)
    OperasyonKodu VARCHAR(100),      -- Metin (Örn: FANTAZI)
    OperasyonNumarasi VARCHAR(50),   -- Metin (Örn: A00421)
    OperasyonAciklamasi VARCHAR(255),-- Metin (Örn: FANTAZI-32M/DK-%80)
    FiyatBirimi DECIMAL(18,4),       -- Sayısal (Örn: 1.000,00)
    Fiyat DECIMAL(18,4),             -- Sayısal (Örn: 10.712,000)
    ParaBirimi VARCHAR(20),          -- Metin (Örn: USD)
    Fire DECIMAL(10,4)               -- Sayısal (Örn: 3,300)
);


SELECT * FROM ProformaMaliyet