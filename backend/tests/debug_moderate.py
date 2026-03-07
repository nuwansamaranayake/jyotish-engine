from src.services.mrityu_bhaga_service import MrityuBhagaService

s = MrityuBhagaService()
r = s.analyze_chart([{'name': 'Moon', 'longitude': 113.5}], orb=1.0)

moon = r.all_planets['Moon']
print(f"Sign: {moon.sign}")
print(f"Degree in sign: {moon.planet_degree_in_sign}")
print(f"MB degree: {moon.mrityu_bhaga_degree}")
print(f"Distance: {moon.distance}")
print(f"Proximity: {moon.proximity}")
print(f"Is on MB: {moon.is_on_mrityu_bhaga}")
