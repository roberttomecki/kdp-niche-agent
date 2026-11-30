"""Dane o monetach USA użyte w książce. Źródła: US Mint (usmint.gov) – programy monet obiegowych,
komunikat o końcu produkcji centa (12.11.2025), program Semiquincentennial 2026.
Każda zmiana tutaj = sprawdzić ponownie ze źródłem."""

STATE_QUARTERS = [  # 1999–2008, kolejność wydania
    (1999, ["Delaware", "Pennsylvania", "New Jersey", "Georgia", "Connecticut"]),
    (2000, ["Massachusetts", "Maryland", "South Carolina", "New Hampshire", "Virginia"]),
    (2001, ["New York", "North Carolina", "Rhode Island", "Vermont", "Kentucky"]),
    (2002, ["Tennessee", "Ohio", "Louisiana", "Indiana", "Mississippi"]),
    (2003, ["Illinois", "Alabama", "Maine", "Missouri", "Arkansas"]),
    (2004, ["Michigan", "Florida", "Texas", "Iowa", "Wisconsin"]),
    (2005, ["California", "Minnesota", "Oregon", "Kansas", "West Virginia"]),
    (2006, ["Nevada", "Nebraska", "Colorado", "North Dakota", "South Dakota"]),
    (2007, ["Montana", "Washington", "Idaho", "Wyoming", "Utah"]),
    (2008, ["Oklahoma", "New Mexico", "Arizona", "Alaska", "Hawaii"]),
]

DC_TERRITORIES = [  # 2009
    "District of Columbia", "Puerto Rico", "Guam", "American Samoa",
    "U.S. Virgin Islands", "Northern Mariana Islands",
]

AMERICA_THE_BEAUTIFUL = [  # 2010–2021, 56 projektów: (rok, miejsce, stan/terytorium)
    (2010, "Hot Springs", "AR"), (2010, "Yellowstone", "WY"), (2010, "Yosemite", "CA"),
    (2010, "Grand Canyon", "AZ"), (2010, "Mount Hood", "OR"),
    (2011, "Gettysburg", "PA"), (2011, "Glacier", "MT"), (2011, "Olympic", "WA"),
    (2011, "Vicksburg", "MS"), (2011, "Chickasaw", "OK"),
    (2012, "El Yunque", "PR"), (2012, "Chaco Culture", "NM"), (2012, "Acadia", "ME"),
    (2012, "Hawai'i Volcanoes", "HI"), (2012, "Denali", "AK"),
    (2013, "White Mountain", "NH"), (2013, "Perry's Victory", "OH"), (2013, "Great Basin", "NV"),
    (2013, "Fort McHenry", "MD"), (2013, "Mount Rushmore", "SD"),
    (2014, "Great Smoky Mountains", "TN"), (2014, "Shenandoah", "VA"), (2014, "Arches", "UT"),
    (2014, "Great Sand Dunes", "CO"), (2014, "Everglades", "FL"),
    (2015, "Homestead", "NE"), (2015, "Kisatchie", "LA"), (2015, "Blue Ridge Parkway", "NC"),
    (2015, "Bombay Hook", "DE"), (2015, "Saratoga", "NY"),
    (2016, "Shawnee", "IL"), (2016, "Cumberland Gap", "KY"), (2016, "Harpers Ferry", "WV"),
    (2016, "Theodore Roosevelt", "ND"), (2016, "Fort Moultrie", "SC"),
    (2017, "Effigy Mounds", "IA"), (2017, "Frederick Douglass", "DC"), (2017, "Ozark Riverways", "MO"),
    (2017, "Ellis Island", "NJ"), (2017, "George Rogers Clark", "IN"),
    (2018, "Pictured Rocks", "MI"), (2018, "Apostle Islands", "WI"), (2018, "Voyageurs", "MN"),
    (2018, "Cumberland Island", "GA"), (2018, "Block Island", "RI"),
    (2019, "Lowell", "MA"), (2019, "American Memorial Park", "MP"), (2019, "War in the Pacific", "GU"),
    (2019, "San Antonio Missions", "TX"), (2019, "River of No Return", "ID"),
    (2020, "American Samoa", "AS"), (2020, "Weir Farm", "CT"), (2020, "Salt River Bay", "VI"),
    (2020, "Marsh-Billings-Rockefeller", "VT"), (2020, "Tallgrass Prairie", "KS"),
    (2021, "Tuskegee Airmen", "AL"),
]

AMERICAN_WOMEN = [  # 2022–2025
    (2022, ["Maya Angelou", "Sally Ride", "Wilma Mankiller", "Nina Otero-Warren", "Anna May Wong"]),
    (2023, ["Bessie Coleman", "Edith Kanaka'ole", "Eleanor Roosevelt", "Jovita Idar", "Maria Tallchief"]),
    (2024, ["Patsy Takemoto Mink", "Mary Edwards Walker", "Pauli Murray", "Zitkala-Ša", "Celia Cruz"]),
    (2025, ["Ida B. Wells", "Juliette Gordon Low", "Vera Rubin", "Stacey Park Milbern", "Althea Gibson"]),
]

SEMIQ_2026_QUARTERS = [  # dual date 1776 ~ 2026, kolejność wejścia do obiegu
    "Mayflower Compact", "Revolutionary War", "Declaration of Independence",
    "U.S. Constitution", "Gettysburg Address",
]

SPECIAL_COINS = [  # (moneta, lata) – rzeczy do znalezienia w drobnych
    ("Bicentennial quarter (drummer, dated 1776-1976)", "1975-76"),
    ("Bicentennial half dollar (dated 1776-1976)", "1975-76"),
    ("Westward Journey nickel: Peace Medal", "2004"),
    ("Westward Journey nickel: Keelboat", "2004"),
    ("Westward Journey nickel: American Bison", "2005"),
    ("Westward Journey nickel: Ocean in View", "2005"),
    ("Lincoln cent: log cabin birthplace", "2009"),
    ("Lincoln cent: Indiana boyhood", "2009"),
    ("Lincoln cent: Illinois lawyer", "2009"),
    ("Lincoln cent: U.S. Capitol presidency", "2009"),
    ("Penny with a P mint mark", "2017"),
    ("W quarter (West Point mint mark)", "2019-20"),
    ("Dime dated 1776 ~ 2026", "2026"),
    ("Nickel dated 1776 ~ 2026", "2026"),
    ("Half dollar dated 1776 ~ 2026", "2026"),
]

# (nazwa, kto zwykle na awersie, rozmiar mm)
COINS = [
    ("Penny (1 cent)", "Abraham Lincoln", "19.05"),
    ("Nickel (5 cents)", "Thomas Jefferson", "21.21"),
    ("Dime (10 cents)", "Franklin D. Roosevelt", "17.91"),
    ("Quarter (25 cents)", "George Washington", "24.26"),
    ("Half dollar (50 cents)", "John F. Kennedy", "30.61"),
    ("Dollar coin", "Sacagawea, presidents and more", "26.49"),
]

# 50 wyzwań: (tytuł, wskazówka, gwiazdki 1–3)
CHALLENGES = [
    ("Birthday Coin", "Find a coin from the year you were born.", 1),
    ("Family Year", "Find a coin from the year a parent or grandparent was born.", 2),
    ("Four of a Kind", "Find a penny, nickel, dime and quarter that all have the same year.", 2),
    ("Mint Mark Detective", "Find one coin with a D mint mark and one with a P mint mark.", 1),
    ("No Letter at All", "Find a penny with no mint mark. It was made in Philadelphia!", 1),
    ("The Rare P Penny", "Find a 2017 penny with a P under the date. It is the only year with a P.", 3),
    ("Wheat Penny", "Find a penny from 1958 or older with two wheat stalks on the back.", 3),
    ("Memorial Penny", "Find a penny from 1959 to 2008 with the Lincoln Memorial on the back.", 1),
    ("Shield Penny", "Find a penny from 2010 or later with a shield on the back.", 1),
    ("Lincoln's Life Story", "Find all four different 2009 pennies (cabin, Indiana, Illinois, Capitol).", 3),
    ("Real Copper", "Find a penny dated 1981 or older. It is mostly copper!", 1),
    ("Groovy Seventies", "Find any coin from the 1970s.", 1),
    ("Golden Oldie", "Find a coin that is more than 50 years old.", 2),
    ("Westward Journey", "Find a 2004 or 2005 nickel with a special back design.", 2),
    ("War Nickel", "Find a 1942-1945 nickel with a big mint mark above the building.", 3),
    ("Twentieth Century Nickel", "Find a nickel dated 1999 or earlier.", 1),
    ("Silver Treasure", "Find a dime or quarter dated 1964 or earlier. It is made of silver!", 3),
    ("Drummer Boy", "Find a quarter with the double date 1776-1976.", 2),
    ("Home Sweet Home", "Find the state quarter of the state where you live.", 2),
    ("Been There", "Find a state quarter from a state you have visited.", 2),
    ("Beyond the States", "Find a 2009 quarter for D.C. or a U.S. territory.", 2),
    ("Dream Trip", "Find a national park quarter for a place you want to visit.", 2),
    ("The W Quarter", "Find a 2019 or 2020 quarter with a W mint mark.", 3),
    ("Women Who Made History", "Find any American Women quarter (2022-2025).", 1),
    ("America Turns 250", "Find a quarter with the double date 1776 ~ 2026.", 1),
    ("All Five for 250", "Find all five different 2026 quarter designs.", 3),
    ("New Dime on the Block", "Find a dime dated 1776 ~ 2026.", 2),
    ("Half a Dollar", "Find a half dollar coin.", 2),
    ("Golden Dollar", "Find a dollar coin of any kind.", 2),
    ("Twin Years", "Find two coins with the same year but different mint marks.", 1),
    ("Decade Ladder", "Find coins from five decades in a row (like 1980s to 2020s).", 2),
    ("Oldest in the Jar", "Find the oldest coin in your family's change jar.", 1),
    ("Sharp Shooter", "Find a coin made before 1990 that still looks Very Fine or better.", 2),
    ("Oops Coin", "Look with a magnifier for a mistake, like doubled letters or an off-center design.", 3),
    ("Lucky Coin", "Ask a family member about a coin they keep for luck. Write its story.", 1),
    ("Animal Spotter", "Find a quarter with an animal on the back.", 1),
    ("Sky and Space", "Find a quarter with an airplane, an astronaut or stars on it.", 2),
    ("Lighthouse Keeper", "Find a quarter with a lighthouse (try Maine or Acadia).", 2),
    ("M is for Mint", "Find a state quarter from a state that starts with M.", 1),
    ("Five in a Row", "Find coins from five years in a row (like 2011, 2012, 2013, 2014, 2015).", 2),
    ("Roll Hunter", "With a grown-up, get a bank roll of coins and search every one.", 2),
    ("Shiny and Red", "Find a penny that still looks bright and new.", 1),
    ("First Day of School", "Find a coin from the year you started school.", 1),
    ("Coast to Coast", "Find state quarters from an Atlantic state and a Pacific state.", 2),
    ("Fair Trade", "Trade a coin with a friend or family member. Log it in the trade log.", 1),
    ("P and D Pair", "Find the same state quarter from both Philadelphia (P) and Denver (D).", 2),
    ("Row of Ten", "Check off ten state quarters in your checklist.", 2),
    ("World Traveler", "Find a coin from another country in your change.", 2),
    ("Coin Teacher", "Teach someone how to find the date and mint mark on a coin.", 1),
    ("Hunter's Pride", "Choose your best find ever and fill in a Star Find page about it.", 1),
]

RANKS = [(0, "Rookie Hunter"), (20, "Coin Explorer"), (45, "Treasure Hunter"), (75, "Master Coin Hunter")]
