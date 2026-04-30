import psycopg2
from api_request import fetch_weather_data

def conect_to_db():
    print("Connecting to the database...")
    try:
      conn = psycopg2.connect(
        host="db",
        port=5432,
        database="weather_data_db",
        user="postgres",
        password="password"
      )
      return conn
    except psycopg2.Error as e:
      print("Error connecting to the database:", e)
      raise

conn = conect_to_db()


def create_table(conn):
    print("Creating table if it doesn't exist...")
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE SCHEMA IF NOT EXISTS dev;
                CREATE TABLE IF NOT EXISTS dev.raw_weather_data (
                    id SERIAL PRIMARY KEY,
                    city TEXT,
                    temperature FLOAT,
                    weather_description TEXT,
                    wind_speed FLOAT,
                    time TIMESTAMP,
                    inserted_at TIMESTAMP DEFAULT NOW(),
                    utc_offset TEXT
                );
            """)
            conn.commit()
            print("Table created successfully!")
    except psycopg2.Error as e:
        print("Error creating table:", e)
        raise

conn = conect_to_db()
create_table(conn)

def insert_weather_data(conn, data):
    print("Inserting weather data into the database...")
    try:
        weather = data['current']
        location = data['location']
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO dev.raw_weather_data (city, temperature, weather_description, wind_speed, time, inserted_at, utc_offset)
                VALUES (%s, %s, %s, %s, %s, NOW(), %s)
            """, (
                location['name'],
                weather['temperature'],
                weather['weather_descriptions'][0],
                weather['wind_speed'],
                location['localtime'],
                location['utc_offset']
            ))
            conn.commit()
            print("Weather data inserted successfully!")
    except psycopg2.Error as e:
        print("Error inserting weather data:", e)
        raise


def main():
  try:
    data = fetch_weather_data()
    conn = conect_to_db()
    create_table(conn)
    insert_weather_data(conn, data)
  except Exception as e:
    print("An error occurred in the main function:", e)
    raise
  finally:
    if 'conn' in locals() and conn:
      conn.close()
      print("Database connection closed.")

