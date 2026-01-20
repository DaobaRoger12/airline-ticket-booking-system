-- Airlines
insert into airline values("Emirates");
insert into airline values("Korea Air");
insert into airline values("Vietnam Airlines");
insert into airline values("Delta Airlines");
insert into airline values("Lufthansa");  
insert into airline values("All Nippon Airways");
insert into airline values("American Airlines");
insert into airline values("Air France");  

-- Airports
insert into airport values("Heathrow", "London");
insert into airport values("O'Hare", "Chicago");
insert into airport values("JFK", "NYC");
insert into airport values("Changi", "Singapore");
insert into airport values("Tan Son Nhat", "HCMC");
insert into airport values("Incheon", "Seoul");  
insert into airport values("DFW", "Dallas");
insert into airport values("Narita", "Tokyo"); 

-- Airplanes
insert into airplane values("Emirates", 777, 250);
insert into airplane values("Korea Air", 777, 250);
insert into airplane values("Korea Air", 797, 250);
insert into airplane values("Lufthansa", 777, 250);
insert into airplane values("Air France", 787, 350);
insert into airplane values("All Nippon Airways", 797, 450);
insert into airplane values("Vietnam Airlines", 777, 500);
insert into airplane values("American Airlines", 350 ,500);
insert into airplane values("Delta Airlines", 777, 250);  

-- Flights
-- Summary: 
  -- JFK - O'Hare and vice versa
  -- Incheon - JFK
  -- Tan Son Nhat - JFK
  -- Narita - O'Hare
  -- JFK - DFW
insert into flight values("Emirates", 9911, "JFK",  "2026-06-19 22:30:00", "O'Hare", "2026-06-20 06:00:00", 800, "Upcoming", 777);
insert into flight values("Delta Airlines", 805, "O'Hare", "2026-04-03 20:45:00", "JFK", "2026-04-04 07:00:00", 499, "Upcoming", 777);
insert into flight values("Delta Airlines", 806, "O'Hare", "2026-04-02 19:45:00", "JFK",  "2026-04-02 23:00:00", 299, "Upcoming", 777);
insert into flight values("Korea Air", 77, "Incheon", "2026-04-30 19:45:00", "JFK",  "2026-05-01 23:00:00", 2990, "Upcoming", 777);
insert into flight values("Korea Air", 67, "Incheon", "2026-04-30 3:00:00", "JFK",  "2026-05-02 23:00:00", 1990, "Upcoming", 777);
insert into flight values("Korea Air", 97, "Incheon", "2026-04-30 7:00:00", "JFK",  "2026-04-30 23:00:00", 4990, "Upcoming", 797);  
insert into flight values("Vietnam Airlines", 103, "Tan Son Nhat", "2026-04-30 19:45:00", "JFK",  "2026-05-02 23:00:00", 1099, "Upcoming", 777);
insert into flight values("All Nippon Airways", 567, "Narita", "2026-05-19 19:45:00", "O'Hare",  "2026-05-20 23:00:00", 2990, "Upcoming", 797);
insert into flight values("Delta Airlines", 23, "JFK",  "2026-04-19 22:30:00", "DFW", "2026-04-20 06:00:00", 800, "Upcoming", 777);  
insert into flight values("Lufthansa", 57, "JFK",  "2026-04-19 22:30:00", "DFW", "2026-04-20 06:00:00", 800, "Upcoming", 777);  
insert into flight values("American Airlines", 789, "JFK",  "2026-04-19 22:30:00", "DFW", "2026-04-20 06:00:00", 800, "Upcoming", 350);    


insert into customer values("bob.henderson@gmail.com", "Bob", "202cb962ac59075b964b07152d234b70", "55", "Jay St", "Brooklyn", "NY", "123", "123", "2027-12-12", "USA", "1960-01-01");
insert into customer values("marie.henderson@gmail.com", "Marie", "202cb962ac59075b964b07152d234b70", "55", "Jay St", "Brooklyn", "NY", "123", "123", "2027-12-12", "USA", "1965-05-06");

insert into booking_agent values("xl5199@nyu.edu", "202cb962ac59075b964b07152d234b70", "123");

insert into airline_staff values("simon", "202cb962ac59075b964b07152d234b70", "Neal", "Caffrey", "1980-12-12", "Korea Air");

INSERT INTO `permission` (`username`, `permission_type`) VALUES ('simon', 'admin');

INSERT INTO ticket (ticket_id, airline_name, flight_num) VALUES
(1001, 'All Nippon Airways', 567),
(1002, 'American Airlines', 789),
(1003, 'Delta Airlines', 23),
(1004, 'Delta Airlines', 805),
(1005, 'Delta Airlines', 806),
(1006, 'Emirates', 9911),
(1007, 'Korea Air', 67),
(1008, 'Korea Air', 77),
(1009, 'Korea Air', 97),
(1010, 'Lufthansa', 57),
(1011, 'All Nippon Airways', 567),
(1012, 'American Airlines', 789),
(1013, 'Delta Airlines', 23),
(1014, 'Delta Airlines', 805),
(1015, 'Delta Airlines', 806),
(1016, 'Emirates', 9911),
(1017, 'Korea Air', 67),
(1018, 'Korea Air', 77),
(1019, 'Korea Air', 97),
(1020, 'Lufthansa', 57);

INSERT INTO purchases (ticket_id, customer_email, booking_agent_id, purchase_date) VALUES
(1001, 'bob.henderson@gmail.com', 123, '2025-03-05'),
(1002, 'marie.henderson@gmail.com', 123, '2025-03-10'),
(1003, 'bob.henderson@gmail.com', 123, '2025-03-15'),
(1004, 'marie.henderson@gmail.com', 123, '2025-03-20'),
(1005, 'bob.henderson@gmail.com', 123, '2025-03-25'),
(1006, 'marie.henderson@gmail.com', 123, '2025-04-01'),
(1007, 'bob.henderson@gmail.com', 123, '2025-04-07'),
(1008, 'marie.henderson@gmail.com', 123, '2025-04-12'),
(1009, 'bob.henderson@gmail.com', 123, '2025-04-18'),
(1010, 'marie.henderson@gmail.com', 123, '2025-04-24'),
(1011, 'bob.henderson@gmail.com', 123, '2025-03-10'),
(1012, 'marie.henderson@gmail.com', 123, '2025-03-15'),
(1013, 'bob.henderson@gmail.com', 123, '2025-03-20'),
(1014, 'marie.henderson@gmail.com', 123, '2025-04-25'),
(1015, 'bob.henderson@gmail.com', 123, '2025-04-30'),
(1016, 'marie.henderson@gmail.com', 123, '2025-05-05'),
(1017, 'bob.henderson@gmail.com', 123, '2025-05-10'),
(1018, 'marie.henderson@gmail.com', 123, '2025-05-15'),
(1019, 'bob.henderson@gmail.com', 123, '2025-05-20'),
(1020, 'marie.henderson@gmail.com', 123, '2025-05-25');




