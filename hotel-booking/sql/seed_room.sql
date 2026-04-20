SELECT COUNT(*)
FROM rooms
WHERE room_type = 'Single';

INSERT INTO rooms (room_type, price) VALUES
('Single', 1000),
('Double', 1800),
('Deluxe', 2500);