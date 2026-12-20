-- Jalankan sekali pada database yang sudah dibuat dengan schema.sql versi lama.
-- Nilai password yang sudah tersimpan tetap dipertahankan.
ALTER TABLE users MODIFY COLUMN password VARCHAR(255) NULL DEFAULT NULL;
