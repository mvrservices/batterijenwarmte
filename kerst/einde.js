// Kerstpagina is zichtbaar tot 1 januari 2027 00.00 uur; daarna door naar de homepage.
if(Date.now()>=Date.parse('2027-01-01T00:00:00+01:00'))location.replace('/');
