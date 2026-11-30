---
id: SPEAK-3419
jira: SPEAK-3419
title: VECTOR_DISTANCE - Similarity Search in MySQL
layout: single
speakers:
- catalin_besleaga
talk_url: https://github.com/mysql/mysql-server/pull/860
presentation_date: '2026-11-04'
presentation_date_end: ''
presentation_time: ''
room: ''
talk_year: '2026'
event: November 2026 MySQL Contributor Summit
event_jira: SPEAK-3415
event_status: Done
event_date_start: '2026-11-04'
event_date_end: '2026-11-05'
event_url: https://blogs.oracle.com/mysql/november-2026-mysql-contributor-summit-advancing-community-collaboration
event_location: ''
talk_tags:
- MySQL
- Video
slides: ''
video: https://www.youtube.com/watch?v=Gdjn2lkBY28
youtube_id: Gdjn2lkBY28
images:
- talks/2026/2026-11-04-vector-distance-similarity-search-in-mysql.png
---
Proposed MySQL vector distance functions let you compare embeddings and run similarity search in SQL, without exporting the data to another system.

DISTANCE() and its synonym VECTOR_DISTANCE() take two vectors and a metric: Euclidean, squared Euclidean, cosine, dot product, or Manhattan. The functions check that the vectors match in dimension and length and reject invalid numbers. The implementation keeps results consistent across CPU architectures and calculates distances with scalar, AVX2, and AVX-512 kernels.

Isolated benchmarks show about a fivefold to tenfold speedup. End-to-end SQL gains depend on the vector size and on how much of the query time is the distance calculation. This is a pull request for MySQL, not a feature in MySQL Community Edition yet. Windows support and a vector index are still open.