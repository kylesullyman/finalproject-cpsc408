-- Local compatibility tables for the desktop application's older schema.
USE CampusStage;
CREATE TABLE Artist (artistID INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL, genre VARCHAR(100));
INSERT INTO Artist SELECT performerID, name, genre FROM Performers;
CREATE TABLE Venue (venueID INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(200), address VARCHAR(200), city VARCHAR(50), state VARCHAR(50), capacity INT);
INSERT INTO Venue SELECT venueID, name, location, '', '', capacity FROM Venues;
CREATE TABLE Event (eventID INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(200), date DATETIME, venueID INT, is_deleted BOOLEAN DEFAULT FALSE, FOREIGN KEY (venueID) REFERENCES Venue(venueID));
INSERT INTO Event SELECT eventID, name, TIMESTAMP(eventDate,eventTime), venueID, status='Cancelled' FROM Events;
CREATE TABLE ArtistEvent (artistID INT, eventID INT, PRIMARY KEY(artistID,eventID), FOREIGN KEY(artistID) REFERENCES Artist(artistID), FOREIGN KEY(eventID) REFERENCES Event(eventID));
INSERT INTO ArtistEvent SELECT performerID,eventID FROM EventPerformers;
CREATE TABLE Ticket (ticketID INT AUTO_INCREMENT PRIMARY KEY, price DECIMAL(10,2), tier VARCHAR(20), purchaseDate DATE, eventID INT, attendeeID INT, FOREIGN KEY(eventID) REFERENCES Event(eventID), FOREIGN KEY(attendeeID) REFERENCES Attendees(attendeeID));
INSERT INTO Ticket SELECT t.ticketID,e.ticketPrice,'General',DATE(t.reservationDate),t.eventID,t.attendeeID FROM Tickets t JOIN Events e ON e.eventID=t.eventID WHERE t.status='Reserved';
CREATE VIEW vArtistInfo AS SELECT name,genre FROM Artist;
CREATE VIEW vVenueInfo AS SELECT name,address,city,state,capacity FROM Venue;
CREATE VIEW vEventInfo AS SELECT e.name AS event_name,e.date,v.name AS venue_name,v.city,v.state FROM Event e JOIN Venue v ON e.venueID=v.venueID WHERE e.is_deleted=FALSE;

-- Booking uses the desktop event as its source of truth.
ALTER TABLE Event ADD COLUMN ticketPrice DECIMAL(10,2) NOT NULL DEFAULT 0;
ALTER TABLE Event ADD COLUMN reservationLimit INT NOT NULL DEFAULT 100;
UPDATE Event e JOIN Events source ON source.eventID=e.eventID
SET e.ticketPrice=source.ticketPrice,e.reservationLimit=source.reservationLimit;
