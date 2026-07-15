-- SPOTIFY TRENDS ANALYSIS - SQL ANALYTICS LAYER

-- 1. ENERGY TREND OVER DECADES
SELECT decade, total_tracks, avg_energy, avg_danceability, avg_valence, avg_tempo
FROM spotify.decade_trends ORDER BY decade;

-- 2. HAPPIEST vs SADDEST DECADES
SELECT decade, avg_valence, RANK() OVER (ORDER BY avg_valence DESC) AS happiness_rank
FROM spotify.decade_trends ORDER BY happiness_rank;

-- 3. MOOD DISTRIBUTION
SELECT mood, energy_category, track_count,
ROUND(track_count * 100.0 / SUM(track_count) OVER (), 2) AS pct_of_total
FROM spotify.mood_distribution ORDER BY track_count DESC;

-- 4. EXPLICIT CONTENT GROWTH
SELECT year,
SUM(CASE WHEN explicit = 'Yes' THEN track_count ELSE 0 END) AS explicit_tracks,
SUM(CASE WHEN explicit = 'No' THEN track_count ELSE 0 END) AS clean_tracks,
SUM(track_count) AS total_tracks,
ROUND(SUM(CASE WHEN explicit = 'Yes' THEN track_count ELSE 0 END) * 100.0 / SUM(track_count), 2) AS explicit_pct
FROM spotify.explicit_trends GROUP BY year ORDER BY year;

-- 5. TOP 10 DANCEABLE ARTISTS
SELECT artist_name, COUNT(*) AS track_count,
ROUND(AVG(danceability)::numeric, 3) AS avg_danceability,
ROUND(AVG(energy)::numeric, 3) AS avg_energy
FROM spotify.tracks GROUP BY artist_name HAVING COUNT(*) >= 5
ORDER BY avg_danceability DESC LIMIT 10;

-- 6. TOP 10 ENERGETIC ARTISTS
SELECT artist_name, COUNT(*) AS track_count,
ROUND(AVG(energy)::numeric, 3) AS avg_energy,
ROUND(AVG(tempo)::numeric, 2) AS avg_tempo
FROM spotify.tracks GROUP BY artist_name HAVING COUNT(*) >= 5
ORDER BY avg_energy DESC LIMIT 10;

-- 7. SONG DURATION BY DECADE
SELECT decade, ROUND((avg_duration_sec/60)::numeric, 2) AS avg_duration_min
FROM spotify.decade_trends ORDER BY decade;

-- 8. TEMPO TRENDS BY DECADE
SELECT decade, avg_tempo,
ROUND((avg_tempo - LAG(avg_tempo) OVER (ORDER BY decade))::numeric, 2) AS tempo_change
FROM spotify.decade_trends ORDER BY decade;

-- 9. MOST PRODUCTIVE YEARS
SELECT year, total_tracks FROM spotify.year_trends
ORDER BY total_tracks DESC LIMIT 10;

-- 10. ACOUSTIC vs ELECTRONIC TREND
SELECT decade,
ROUND(AVG(acousticness)::numeric, 3) AS avg_acousticness,
ROUND(AVG(instrumentalness)::numeric, 3) AS avg_instrumentalness,
ROUND(AVG(energy)::numeric, 3) AS avg_energy
FROM spotify.tracks GROUP BY decade ORDER BY decade;
