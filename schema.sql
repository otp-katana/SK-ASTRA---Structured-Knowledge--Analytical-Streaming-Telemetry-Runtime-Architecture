-- ==========================================
-- 1. Boyut Tablosu: Dil Kodları ve 3D Harita Koordinatları
-- ==========================================
CREATE TABLE IF NOT EXISTS dim_cografya (
    wiki_code VARCHAR(20) PRIMARY KEY,
    dil_adi VARCHAR(50),
    temsili_ulke VARCHAR(50),
    bolge VARCHAR(30),
    enlem NUMERIC(9, 6),
    boylam NUMERIC(9, 6)
);

-- En aktif 20 küresel Vikipedi dilinin koordinat verileri
INSERT INTO dim_cografya (wiki_code, dil_adi, temsili_ulke, bolge, enlem, boylam) VALUES
('enwiki', 'İngilizce', 'United States', 'Kuzey Amerika', 39.828300, -98.579500),
('trwiki', 'Türkçe', 'Turkey', 'Avrupa / Asya', 38.963700, 35.243300),
('dewiki', 'Almanca', 'Germany', 'Avrupa', 51.165700, 10.451500),
('frwiki', 'Fransızca', 'France', 'Avrupa', 46.227600, 2.213700),
('eswiki', 'İspanyolca', 'Spain', 'Avrupa', 40.463700, -3.749200),
('ruwiki', 'Rusça', 'Russia', 'Avrupa / Asya', 61.524000, 105.318800),
('jawiki', 'Japonca', 'Japan', 'Asya', 36.204800, 138.252900),
('zhwiki', 'Çince', 'China', 'Asya', 35.861700, 104.195400),
('itwiki', 'İtalyanca', 'Italy', 'Avrupa', 41.871900, 12.567400),
('ptwiki', 'Portekizce', 'Brazil', 'Güney Amerika', -14.235000, -51.925300),
('arwiki', 'Arapça', 'Saudi Arabia', 'Orta Doğu', 23.885900, 45.079200),
('plwiki', 'Lehçe', 'Poland', 'Avrupa', 51.919400, 19.145100),
('nlwiki', 'Felemenkçe', 'Netherlands', 'Avrupa', 52.132600, 5.291300),
('kowiki', 'Korece', 'South Korea', 'Asya', 35.907800, 127.766900),
('svwiki', 'İsveççe', 'Sweden', 'Avrupa', 60.128200, 18.643500),
('ukwiki', 'Ukraynaca', 'Ukraine', 'Avrupa', 48.379400, 31.165600),
('fawiki', 'Farsça', 'Iran', 'Orta Doğu', 32.427900, 53.688000),
('hewiki', 'İbranice', 'Israel', 'Orta Doğu', 31.046100, 34.851600),
('idwiki', 'Endonezce', 'Indonesia', 'Asya', -0.789300, 113.921300),
('hiwiki', 'Hintçe', 'India', 'Asya', 20.593700, 78.962900)
ON CONFLICT (wiki_code) DO NOTHING;

-- ==========================================
-- 2. Olgu (Fact) Tablosu: Wikimedia Canlı Değişiklik Akışı
-- ==========================================
CREATE TABLE IF NOT EXISTS fact_edits (
    edit_id SERIAL PRIMARY KEY,
    wiki_code VARCHAR(20),
    sayfa_basligi TEXT,
    kullanici_adi VARCHAR(150),
    bot_mu BOOLEAN,
    islem_turu VARCHAR(30),
    bayt_farki INT,
    zaman_damgasi TIMESTAMPTZ,
    ad_alani INT,
    kucuk_duzenleme_mi BOOLEAN,
    geri_alma_mi BOOLEAN,
    yorum TEXT
);

-- ==========================================
-- 3. Sorgu Performansı İndeksleri
-- ==========================================
CREATE INDEX IF NOT EXISTS idx_fact_wiki ON fact_edits(wiki_code);
CREATE INDEX IF NOT EXISTS idx_fact_time ON fact_edits(zaman_damgasi);