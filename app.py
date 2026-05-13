from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3, os

app = Flask(__name__)
app.secret_key = 'wanderbase_secret_2025'
DB_PATH = os.path.join(os.path.dirname(__file__), 'Orbial.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """สร้างตารางและ Mock Data (รันครั้งแรกเท่านั้น)"""
    conn = get_db()
    c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS Destinations (
        Destination_ID  INTEGER PRIMARY KEY AUTOINCREMENT,
        Name            TEXT    NOT NULL,
        Country         TEXT    NOT NULL,
        Region          TEXT    NOT NULL,
        Climate         TEXT    NOT NULL,
        Description     TEXT,
        Best_Season     TEXT,
        Latitude        REAL,
        Longitude       REAL
    );
    CREATE TABLE IF NOT EXISTS Travelers (
        Traveler_ID     INTEGER PRIMARY KEY AUTOINCREMENT,
        Full_Name       TEXT    NOT NULL,
        Passport_No     TEXT    NOT NULL UNIQUE,
        Nationality     TEXT    NOT NULL,
        Email           TEXT,
        Phone           TEXT,
        Joined_Date     TEXT    NOT NULL DEFAULT (date('now'))
    );
    CREATE TABLE IF NOT EXISTS Tours (
        Tour_ID         INTEGER PRIMARY KEY AUTOINCREMENT,
        Title           TEXT    NOT NULL,
        Destination_ID  INTEGER NOT NULL,
        Duration_Days   INTEGER NOT NULL,
        Price_Per_Pax   REAL    NOT NULL,
        Max_Capacity    INTEGER NOT NULL,
        Category        TEXT    NOT NULL,
        Status          TEXT    NOT NULL DEFAULT 'Active',
        FOREIGN KEY (Destination_ID) REFERENCES Destinations(Destination_ID)
    );
    CREATE TABLE IF NOT EXISTS Bookings (
        Booking_ID      INTEGER PRIMARY KEY AUTOINCREMENT,
        Traveler_ID     INTEGER NOT NULL,
        Tour_ID         INTEGER NOT NULL,
        Booking_Date    TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
        Departure_Date  TEXT    NOT NULL,
        Pax_Count       INTEGER NOT NULL DEFAULT 1,
        Status          TEXT    NOT NULL DEFAULT 'Confirmed'
                                CHECK(Status IN ('Confirmed','Completed','Cancelled')),
        Special_Request TEXT,
        FOREIGN KEY (Traveler_ID) REFERENCES Travelers(Traveler_ID),
        FOREIGN KEY (Tour_ID)     REFERENCES Tours(Tour_ID)
    );
    CREATE TABLE IF NOT EXISTS Reviews (
        Review_ID       INTEGER PRIMARY KEY AUTOINCREMENT,
        Booking_ID      INTEGER NOT NULL UNIQUE,
        Rating          INTEGER NOT NULL CHECK(Rating BETWEEN 1 AND 5),
        Comment         TEXT,
        Review_Date     TEXT    NOT NULL DEFAULT (date('now')),
        FOREIGN KEY (Booking_ID) REFERENCES Bookings(Booking_ID)
    );
    """)

    if c.execute("SELECT COUNT(*) FROM Destinations").fetchone()[0] > 0:
        conn.close()
        return

    # ── Mock Data: Destinations (10 records) ────────────────────────────────
    c.executescript("""
    INSERT INTO Destinations (Name,Country,Region,Climate,Description,Best_Season,Latitude,Longitude) VALUES
      ('Kyoto',          'Japan',       'East Asia',      'Temperate',
       'Ancient capital with temples, geisha districts and bamboo groves',
       'Spring / Autumn', 35.0116, 135.7681),
      ('Santorini',      'Greece',      'Mediterranean',  'Mediterranean',
       'Volcanic island with whitewashed cliffside villages and stunning sunsets',
       'May–October', 36.3932, 25.4615),
      ('Patagonia',      'Argentina',   'South America',  'Subarctic',
       'Dramatic glaciers, granite peaks and endless windswept steppe',
       'Nov–March', -51.6230, -72.9020),
      ('Marrakech',      'Morocco',     'North Africa',   'Semi-arid',
       'Labyrinthine medina, vibrant souks and Saharan gateway city',
       'Mar–May / Sep–Nov', 31.6295, -7.9811),
      ('Queenstown',     'New Zealand', 'Oceania',        'Oceanic',
       'Adventure capital set on glacial lake with the Remarkables range',
       'Dec–Feb', -45.0312, 168.6626),
      ('Luang Prabang',  'Laos',        'Southeast Asia', 'Tropical',
       'UNESCO town at the Mekong confluence, sacred temples and alms-giving ceremony',
       'Nov–April', 19.8856, 102.1347),
      ('Reykjavik',      'Iceland',     'Nordic',         'Subarctic',
       'Gateway to Northern Lights, geysers, waterfalls and volcanic landscapes',
       'Jun–Aug / Dec–Feb', 64.1355, -21.8954),
      ('Cartagena',      'Colombia',    'Caribbean',      'Tropical',
       'Walled colonial city with vivid facades on the Caribbean coast',
       'Dec–April', 10.3910, -75.4794),
      ('Cappadocia',     'Turkey',      'West Asia',      'Semi-arid',
       'Fairy chimneys, cave hotels and legendary hot-air balloon flights at dawn',
       'Apr–Jun / Sep–Nov', 38.6431, 34.8289),
      ('Chiang Rai',     'Thailand',    'Southeast Asia', 'Tropical',
       'Northern Thai cultural hub, White Temple and Golden Triangle confluence',
       'Nov–February', 19.9105, 99.8406);

    -- Mock Data: Travelers (10 records)
    INSERT INTO Travelers (Full_Name,Passport_No,Nationality,Email,Phone) VALUES
      ('Ariana Voss',      'US-9182736', 'American',  'ariana@mail.com',   '+1-555-0101'),
      ('Lucas Ferreira',   'BR-4718293', 'Brazilian', 'lucas@mail.com',    '+55-11-9900'),
      ('Yuki Tanaka',      'JP-3827465', 'Japanese',  'yuki@mail.com',     '+81-90-1234'),
      ('Sophie Müller',    'DE-5647382', 'German',    'sophie@mail.com',   '+49-170-555'),
      ('Omar Al-Rashidi',  'AE-1928374', 'Emirati',   'omar@mail.com',     '+971-50-999'),
      ('Chloe Beaumont',   'FR-7364829', 'French',    'chloe@mail.com',    '+33-6-1234'),
      ('Daniel Park',      'KR-9182736', 'Korean',    'daniel@mail.com',   '+82-10-5678'),
      ('Isabella Romano',  'IT-6473829', 'Italian',   'isabella@mail.com', '+39-347-000'),
      ('Ethan Blackwood',  'GB-2837465', 'British',   'ethan@mail.com',    '+44-7911-555'),
      ('Camila Torres',    'MX-4738291', 'Mexican',   'camila@mail.com',   '+52-55-8888');

    -- Mock Data: Tours (12 records)
    INSERT INTO Tours (Title,Destination_ID,Duration_Days,Price_Per_Pax,Max_Capacity,Category,Status) VALUES
      ('Sakura & Temples Trail',           1,  8, 1850.00, 12, 'Cultural',  'Active'),
      ('Aegean Sailing Escape',            2,  6, 2200.00, 10, 'Leisure',   'Active'),
      ('Torres del Paine Trek',            3, 10, 3100.00,  8, 'Adventure', 'Active'),
      ('Sahara Edge & Medina Walk',        4,  7, 1600.00, 14, 'Cultural',  'Active'),
      ('Fjordland Adrenaline Pack',        5,  5, 2750.00, 10, 'Adventure', 'Active'),
      ('Mekong Slow Boat Journey',         6,  6, 1200.00, 16, 'Eco',       'Active'),
      ('Aurora & Geothermal Quest',        7,  7, 3500.00, 10, 'Nature',    'Active'),
      ('Colonial Cartagena Discovery',     8,  5, 1400.00, 12, 'Cultural',  'Inactive'),
      ('Balloon & Cave Hotel Cappadocia',  9,  6, 2600.00, 10, 'Leisure',   'Active'),
      ('Golden Triangle Heritage Ride',   10,  5,  980.00, 14, 'Cultural',  'Active'),
      ('Mount Fuji Sunrise Hike',          1,  3,  750.00, 20, 'Adventure', 'Active'),
      ('Oia Sunset Luxury Stay',           2,  4, 3200.00,  6, 'Luxury',    'Active');

    -- Mock Data: Bookings (21 records) — 11 Completed (for Reviews), 8 Confirmed, 2 Cancelled
    INSERT INTO Bookings (Traveler_ID,Tour_ID,Booking_Date,Departure_Date,Pax_Count,Status,Special_Request) VALUES
      (1,  1, datetime('now','-200 days'), '2025-03-20', 2, 'Completed', 'Vegetarian meals'),
      (2,  3, datetime('now','-180 days'), '2025-04-10', 1, 'Completed', NULL),
      (3,  7, datetime('now','-160 days'), '2025-05-15', 2, 'Completed', 'Aurora wake-up call'),
      (4,  2, datetime('now','-140 days'), '2025-04-20', 3, 'Completed', NULL),
      (5,  5, datetime('now','-120 days'), '2025-03-10', 2, 'Completed', NULL),
      (6,  6, datetime('now','-100 days'), '2025-02-28', 1, 'Completed', 'Vegetarian'),
      (7,  4, datetime('now','-90 days'),  '2025-05-01', 4, 'Completed', 'Halal food required'),
      (8, 11, datetime('now','-80 days'),  '2025-05-01', 3, 'Completed', 'Early check-in'),
      (9,  9, datetime('now','-70 days'),  '2025-06-15', 2, 'Completed', NULL),
      (10, 1, datetime('now','-60 days'),  '2025-03-20', 2, 'Completed', NULL),
      (1, 12, datetime('now','-50 days'),  '2025-07-14', 2, 'Completed', NULL),
      (3,  7, datetime('now','-30 days'),  '2025-12-15', 2, 'Confirmed', 'Aurora wake-up call'),
      (4,  2, datetime('now','-20 days'),  '2025-06-05', 3, 'Confirmed', NULL),
      (5,  9, datetime('now','-15 days'),  '2025-09-22', 2, 'Confirmed', 'Anniversary trip'),
      (6, 10, datetime('now','-10 days'),  '2025-11-18', 1, 'Confirmed', NULL),
      (7,  4, datetime('now','-8 days'),   '2025-10-02', 4, 'Confirmed', 'Halal food required'),
      (8, 12, datetime('now','-5 days'),   '2025-07-14', 2, 'Confirmed', NULL),
      (9,  5, datetime('now','-3 days'),   '2026-01-08', 2, 'Confirmed', 'Gluten free'),
      (10, 6, datetime('now','-1 days'),   '2025-12-01', 3, 'Confirmed', 'Child seat needed'),
      (2,  8, datetime('now','-25 days'),  '2025-08-10', 1, 'Cancelled', NULL),
      (3, 10, datetime('now','-35 days'),  '2025-09-05', 2, 'Cancelled', NULL);

    -- Mock Data: Reviews (11 records) — one per Completed booking
    INSERT INTO Reviews (Booking_ID,Rating,Comment,Review_Date) VALUES
      (1,  5, 'Cherry blossoms were absolutely magical. Best trip of my life.',          date('now','-10 days')),
      (2,  4, 'The trek was brutal but the views were worth every painful step.',        date('now','-9 days')),
      (3,  5, 'Saw the Northern Lights on our first night. Truly unbelievable.',         date('now','-8 days')),
      (4,  4, 'Santorini sunsets were breathtaking — the Aegean sailing is a must.',     date('now','-7 days')),
      (5,  3, 'Queenstown was fun but the weather was not on our side.',                 date('now','-6 days')),
      (6,  5, 'Mekong slow boat: the most relaxing trip I have ever taken.',             date('now','-5 days')),
      (7,  4, 'Marrakech is a sensory overload in the best way possible.',               date('now','-4 days')),
      (8,  5, 'Mount Fuji at sunrise is a life-changing experience.',                    date('now','-3 days')),
      (9,  5, 'Cappadocia balloon ride at dawn — a memory I will keep forever.',         date('now','-2 days')),
      (10, 4, 'Second Kyoto trip and still discovering new temples. Love this city.',    date('now','-1 days')),
      (11, 5, 'Oia luxury stay was worth every cent. Pure indulgence.',                  date('now'));
    """)

    conn.commit()
    conn.close()


# ── DASHBOARD ──────────────────────────────────────────────────────────────

@app.route('/')
def dashboard():
    conn = get_db()
    stats = {
        'total_revenue': conn.execute("""
            SELECT COALESCE(SUM(b.Pax_Count * t.Price_Per_Pax),0)
            FROM Bookings b JOIN Tours t ON b.Tour_ID=t.Tour_ID
            WHERE b.Status='Completed'""").fetchone()[0],
        'confirmed':    conn.execute("SELECT COUNT(*) FROM Bookings WHERE Status='Confirmed'").fetchone()[0],
        'destinations': conn.execute("SELECT COUNT(*) FROM Destinations").fetchone()[0],
        'avg_rating':   conn.execute("SELECT ROUND(AVG(Rating),1) FROM Reviews").fetchone()[0] or 0,
    }
    recent_bookings = conn.execute("""
        SELECT b.Booking_ID, tr.Full_Name, tr.Nationality, t.Title AS tour_title,
               d.Name AS dest, d.Country, b.Departure_Date, b.Pax_Count, b.Status,
               (b.Pax_Count * t.Price_Per_Pax) AS total
        FROM Bookings b
        JOIN Travelers tr   ON b.Traveler_ID=tr.Traveler_ID
        JOIN Tours t        ON b.Tour_ID=t.Tour_ID
        JOIN Destinations d ON t.Destination_ID=d.Destination_ID
        ORDER BY b.Booking_Date DESC LIMIT 8
    """).fetchall()
    top_tours = conn.execute("""
        SELECT t.Title, d.Name, d.Country, COUNT(b.Booking_ID) AS trips,
               SUM(b.Pax_Count) AS pax, t.Category
        FROM Tours t
        JOIN Destinations d ON t.Destination_ID=d.Destination_ID
        LEFT JOIN Bookings b ON t.Tour_ID=b.Tour_ID
        GROUP BY t.Tour_ID ORDER BY trips DESC LIMIT 5
    """).fetchall()
    conn.close()
    return render_template('dashboard.html', stats=stats,
                           recent_bookings=recent_bookings, top_tours=top_tours)


# ── DESTINATIONS ───────────────────────────────────────────────────────────

@app.route('/destinations')
def destinations():
    conn = get_db()
    rows = conn.execute("""
        SELECT d.*, COUNT(t.Tour_ID) AS tour_count
        FROM Destinations d LEFT JOIN Tours t ON d.Destination_ID=t.Destination_ID
        GROUP BY d.Destination_ID ORDER BY d.Region, d.Name
    """).fetchall()
    conn.close()
    return render_template('destinations.html', destinations=rows)

@app.route('/destinations/add', methods=['GET','POST'])
def add_destination():
    if request.method == 'POST':
        conn = get_db()
        conn.execute("""INSERT INTO Destinations
            (Name,Country,Region,Climate,Description,Best_Season,Latitude,Longitude)
            VALUES (?,?,?,?,?,?,?,?)""",
            (request.form['name'], request.form['country'], request.form['region'],
             request.form['climate'], request.form['description'],
             request.form['best_season'],
             float(request.form['latitude'] or 0),
             float(request.form['longitude'] or 0)))
        conn.commit(); conn.close()
        flash('Destination added to the atlas.', 'success')
        return redirect(url_for('destinations'))
    return render_template('dest_form.html', action='add', dest=None)

@app.route('/destinations/edit/<int:did>', methods=['GET','POST'])
def edit_destination(did):
    conn = get_db()
    if request.method == 'POST':
        conn.execute("""UPDATE Destinations SET Name=?,Country=?,Region=?,Climate=?,
            Description=?,Best_Season=?,Latitude=?,Longitude=? WHERE Destination_ID=?""",
            (request.form['name'], request.form['country'], request.form['region'],
             request.form['climate'], request.form['description'],
             request.form['best_season'],
             float(request.form['latitude'] or 0),
             float(request.form['longitude'] or 0), did))
        conn.commit(); conn.close()
        flash('Destination updated.', 'success')
        return redirect(url_for('destinations'))
    dest = conn.execute("SELECT * FROM Destinations WHERE Destination_ID=?", (did,)).fetchone()
    conn.close()
    return render_template('dest_form.html', action='edit', dest=dest)

@app.route('/destinations/delete/<int:did>', methods=['POST'])
def delete_destination(did):
    conn = get_db()
    conn.execute("DELETE FROM Destinations WHERE Destination_ID=?", (did,))
    conn.commit(); conn.close()
    flash('Destination removed.', 'success')
    return redirect(url_for('destinations'))


# ── TRAVELERS ──────────────────────────────────────────────────────────────

@app.route('/travelers')
def travelers():
    conn = get_db()
    rows = conn.execute("""
        SELECT tr.*, COUNT(b.Booking_ID) AS trip_count
        FROM Travelers tr LEFT JOIN Bookings b ON tr.Traveler_ID=b.Traveler_ID
        GROUP BY tr.Traveler_ID ORDER BY tr.Full_Name
    """).fetchall()
    conn.close()
    return render_template('travelers.html', travelers=rows)

@app.route('/travelers/add', methods=['GET','POST'])
def add_traveler():
    if request.method == 'POST':
        conn = get_db()
        conn.execute("INSERT INTO Travelers (Full_Name,Passport_No,Nationality,Email,Phone) VALUES (?,?,?,?,?)",
            (request.form['full_name'], request.form['passport_no'],
             request.form['nationality'], request.form['email'], request.form['phone']))
        conn.commit(); conn.close()
        flash('Traveler passport registered.', 'success')
        return redirect(url_for('travelers'))
    return render_template('traveler_form.html', action='add', trav=None)

@app.route('/travelers/edit/<int:tid>', methods=['GET','POST'])
def edit_traveler(tid):
    conn = get_db()
    if request.method == 'POST':
        conn.execute("""UPDATE Travelers SET Full_Name=?,Passport_No=?,Nationality=?,
            Email=?,Phone=? WHERE Traveler_ID=?""",
            (request.form['full_name'], request.form['passport_no'],
             request.form['nationality'], request.form['email'],
             request.form['phone'], tid))
        conn.commit(); conn.close()
        flash('Traveler record updated.', 'success')
        return redirect(url_for('travelers'))
    trav = conn.execute("SELECT * FROM Travelers WHERE Traveler_ID=?", (tid,)).fetchone()
    conn.close()
    return render_template('traveler_form.html', action='edit', trav=trav)

@app.route('/travelers/delete/<int:tid>', methods=['POST'])
def delete_traveler(tid):
    conn = get_db()
    conn.execute("DELETE FROM Travelers WHERE Traveler_ID=?", (tid,))
    conn.commit(); conn.close()
    flash('Traveler removed.', 'success')
    return redirect(url_for('travelers'))


# ── TOURS ──────────────────────────────────────────────────────────────────

@app.route('/tours')
def tours():
    conn = get_db()
    rows = conn.execute("""
        SELECT t.*, d.Name AS dest_name, d.Country,
               COUNT(b.Booking_ID) AS booking_count
        FROM Tours t
        JOIN Destinations d ON t.Destination_ID=d.Destination_ID
        LEFT JOIN Bookings b ON t.Tour_ID=b.Tour_ID
        GROUP BY t.Tour_ID ORDER BY t.Category, t.Title
    """).fetchall()
    conn.close()
    return render_template('tours.html', tours=rows)

@app.route('/tours/add', methods=['GET','POST'])
def add_tour():
    conn = get_db()
    if request.method == 'POST':
        conn.execute("""INSERT INTO Tours
            (Title,Destination_ID,Duration_Days,Price_Per_Pax,Max_Capacity,Category,Status)
            VALUES (?,?,?,?,?,?,?)""",
            (request.form['title'], int(request.form['destination_id']),
             int(request.form['duration']), float(request.form['price']),
             int(request.form['capacity']), request.form['category'],
             request.form['status']))
        conn.commit(); conn.close()
        flash('Tour route added.', 'success')
        return redirect(url_for('tours'))
    dests = conn.execute("SELECT Destination_ID, Name, Country FROM Destinations ORDER BY Name").fetchall()
    conn.close()
    return render_template('tour_form.html', action='add', tour=None, dests=dests)

@app.route('/tours/edit/<int:tid>', methods=['GET','POST'])
def edit_tour(tid):
    conn = get_db()
    if request.method == 'POST':
        conn.execute("""UPDATE Tours SET Title=?,Destination_ID=?,Duration_Days=?,
            Price_Per_Pax=?,Max_Capacity=?,Category=?,Status=? WHERE Tour_ID=?""",
            (request.form['title'], int(request.form['destination_id']),
             int(request.form['duration']), float(request.form['price']),
             int(request.form['capacity']), request.form['category'],
             request.form['status'], tid))
        conn.commit(); conn.close()
        flash('Tour updated.', 'success')
        return redirect(url_for('tours'))
    tour  = conn.execute("SELECT * FROM Tours WHERE Tour_ID=?", (tid,)).fetchone()
    dests = conn.execute("SELECT Destination_ID, Name, Country FROM Destinations ORDER BY Name").fetchall()
    conn.close()
    return render_template('tour_form.html', action='edit', tour=tour, dests=dests)

@app.route('/tours/delete/<int:tid>', methods=['POST'])
def delete_tour(tid):
    conn = get_db()
    conn.execute("DELETE FROM Tours WHERE Tour_ID=?", (tid,))
    conn.commit(); conn.close()
    flash('Tour removed.', 'success')
    return redirect(url_for('tours'))


# ── BOOKINGS ───────────────────────────────────────────────────────────────

@app.route('/bookings')
def bookings():
    conn = get_db()
    rows = conn.execute("""
        SELECT b.*, tr.Full_Name, tr.Nationality, t.Title AS tour_title,
               d.Name AS dest_name, d.Country,
               (b.Pax_Count * t.Price_Per_Pax) AS total_cost,
               r.Rating
        FROM Bookings b
        JOIN Travelers tr   ON b.Traveler_ID=tr.Traveler_ID
        JOIN Tours t        ON b.Tour_ID=t.Tour_ID
        JOIN Destinations d ON t.Destination_ID=d.Destination_ID
        LEFT JOIN Reviews r ON b.Booking_ID=r.Booking_ID
        ORDER BY b.Booking_Date DESC
    """).fetchall()
    conn.close()
    return render_template('bookings.html', bookings=rows)

@app.route('/bookings/add', methods=['GET','POST'])
def add_booking():
    conn = get_db()
    if request.method == 'POST':
        conn.execute("""INSERT INTO Bookings
            (Traveler_ID,Tour_ID,Departure_Date,Pax_Count,Status,Special_Request)
            VALUES (?,?,?,?,?,?)""",
            (int(request.form['traveler_id']), int(request.form['tour_id']),
             request.form['departure_date'], int(request.form['pax_count']),
             request.form['status'], request.form['special_request'] or None))
        conn.commit(); conn.close()
        flash('Booking confirmed. Bon voyage!', 'success')
        return redirect(url_for('bookings'))
    travelers_list = conn.execute(
        "SELECT Traveler_ID, Full_Name, Nationality FROM Travelers ORDER BY Full_Name").fetchall()
    tours_list = conn.execute("""
        SELECT t.Tour_ID, t.Title, d.Name, t.Price_Per_Pax
        FROM Tours t JOIN Destinations d ON t.Destination_ID=d.Destination_ID
        WHERE t.Status='Active' ORDER BY t.Title""").fetchall()
    conn.close()
    return render_template('booking_form.html', action='add', bk=None,
                           travelers=travelers_list, tours=tours_list)

@app.route('/bookings/edit/<int:bid>', methods=['GET','POST'])
def edit_booking(bid):
    conn = get_db()
    if request.method == 'POST':
        conn.execute("""UPDATE Bookings SET Traveler_ID=?,Tour_ID=?,Departure_Date=?,
            Pax_Count=?,Status=?,Special_Request=? WHERE Booking_ID=?""",
            (int(request.form['traveler_id']), int(request.form['tour_id']),
             request.form['departure_date'], int(request.form['pax_count']),
             request.form['status'], request.form['special_request'] or None, bid))
        conn.commit(); conn.close()
        flash('Booking updated.', 'success')
        return redirect(url_for('bookings'))
    bk            = conn.execute("SELECT * FROM Bookings WHERE Booking_ID=?", (bid,)).fetchone()
    travelers_list = conn.execute(
        "SELECT Traveler_ID, Full_Name, Nationality FROM Travelers ORDER BY Full_Name").fetchall()
    tours_list    = conn.execute("""
        SELECT t.Tour_ID, t.Title, d.Name, t.Price_Per_Pax
        FROM Tours t JOIN Destinations d ON t.Destination_ID=d.Destination_ID
        ORDER BY t.Title""").fetchall()
    conn.close()
    return render_template('booking_form.html', action='edit', bk=bk,
                           travelers=travelers_list, tours=tours_list)

@app.route('/bookings/delete/<int:bid>', methods=['POST'])
def delete_booking(bid):
    conn = get_db()
    conn.execute("DELETE FROM Reviews  WHERE Booking_ID=?", (bid,))
    conn.execute("DELETE FROM Bookings WHERE Booking_ID=?", (bid,))
    conn.commit(); conn.close()
    flash('Booking cancelled.', 'success')
    return redirect(url_for('bookings'))


# ── REVIEWS ────────────────────────────────────────────────────────────────

@app.route('/reviews')
def reviews():
    conn = get_db()
    rows = conn.execute("""
        SELECT r.*, b.Departure_Date, tr.Full_Name, tr.Nationality,
               t.Title AS tour_title, d.Name AS dest_name, d.Country
        FROM Reviews r
        JOIN Bookings b     ON r.Booking_ID=b.Booking_ID
        JOIN Travelers tr   ON b.Traveler_ID=tr.Traveler_ID
        JOIN Tours t        ON b.Tour_ID=t.Tour_ID
        JOIN Destinations d ON t.Destination_ID=d.Destination_ID
        ORDER BY r.Review_Date DESC
    """).fetchall()
    conn.close()
    return render_template('reviews.html', reviews=rows)

@app.route('/reviews/add', methods=['GET','POST'])
def add_review():
    conn = get_db()
    if request.method == 'POST':
        conn.execute("INSERT INTO Reviews (Booking_ID,Rating,Comment) VALUES (?,?,?)",
            (int(request.form['booking_id']), int(request.form['rating']),
             request.form['comment'] or None))
        conn.commit(); conn.close()
        flash('Review posted. Thank you!', 'success')
        return redirect(url_for('reviews'))
    bks = conn.execute("""
        SELECT b.Booking_ID, tr.Full_Name, t.Title
        FROM Bookings b
        JOIN Travelers tr ON b.Traveler_ID=tr.Traveler_ID
        JOIN Tours t      ON b.Tour_ID=t.Tour_ID
        WHERE b.Status='Completed'
          AND b.Booking_ID NOT IN (SELECT Booking_ID FROM Reviews)
        ORDER BY b.Booking_Date DESC
    """).fetchall()
    conn.close()
    return render_template('review_form.html', action='add', rev=None, bookings=bks)

@app.route('/reviews/edit/<int:rid>', methods=['GET','POST'])
def edit_review(rid):
    conn = get_db()
    if request.method == 'POST':
        conn.execute("UPDATE Reviews SET Rating=?,Comment=? WHERE Review_ID=?",
            (int(request.form['rating']), request.form['comment'] or None, rid))
        conn.commit(); conn.close()
        flash('Review updated.', 'success')
        return redirect(url_for('reviews'))
    rev = conn.execute("""
        SELECT r.*, tr.Full_Name, t.Title
        FROM Reviews r
        JOIN Bookings b   ON r.Booking_ID=b.Booking_ID
        JOIN Travelers tr ON b.Traveler_ID=tr.Traveler_ID
        JOIN Tours t      ON b.Tour_ID=t.Tour_ID
        WHERE r.Review_ID=?""", (rid,)).fetchone()
    conn.close()
    return render_template('review_form.html', action='edit', rev=rev, bookings=[])

@app.route('/reviews/delete/<int:rid>', methods=['POST'])
def delete_review(rid):
    conn = get_db()
    conn.execute("DELETE FROM Reviews WHERE Review_ID=?", (rid,))
    conn.commit(); conn.close()
    flash('Review removed.', 'success')
    return redirect(url_for('reviews'))


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
