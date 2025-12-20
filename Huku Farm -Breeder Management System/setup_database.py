"""
HUKU FARM V5 - Database Setup with House A Sample Data
"""
import pymysql
from pathlib import Path
import yaml
import hashlib

config = yaml.safe_load(Path('config.yml').read_text())
conn = pymysql.connect(host=config['db']['host'], port=3306, user=config['db']['user'],
                       passwd=config['db']['pw'], db=config['db']['db'], autocommit=True)
cur = conn.cursor()

print("HUKU FARM V5 DATABASE SETUP")
print("=" * 50)

# Drop tables
for t in ['maxweb_hatchery', 'maxweb_house_outputs', 'maxweb_house_inputs',
          'maxweb_ross308_standards', 'maxweb_users', 'maxweb_houses', 'maxweb_employee', 'maxweb_dept']:
    cur.execute(f"DROP TABLE IF EXISTS `{t}`")

# Create tables
cur.execute("""CREATE TABLE maxweb_houses (House_ID INT AUTO_INCREMENT PRIMARY KEY, House_Name VARCHAR(50) NOT NULL UNIQUE, Location VARCHAR(100), Created_At DATETIME DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB""")
for n, l in [('House A', 'North Wing'), ('House B', 'North Wing'), ('House C', 'South Wing'), ('House D', 'South Wing')]:
    cur.execute("INSERT INTO maxweb_houses (House_Name, Location) VALUES (%s, %s)", [n, l])

cur.execute("""CREATE TABLE maxweb_users (uid INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL, email VARCHAR(100) NOT NULL UNIQUE, password VARCHAR(255) NOT NULL, role ENUM('admin','user') DEFAULT 'user', House_ID INT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (House_ID) REFERENCES maxweb_houses(House_ID) ON DELETE SET NULL) ENGINE=InnoDB""")
hp = lambda p: hashlib.md5(('fn607'+p).encode()).hexdigest()
cur.execute("INSERT INTO maxweb_users (name,email,password,role) VALUES (%s,%s,%s,%s)", ['Administrator','admin@hukufarm.com',hp('admin123'),'admin'])
for i,h in enumerate(['A','B','C','D'],1):
    cur.execute("INSERT INTO maxweb_users (name,email,password,role,House_ID) VALUES (%s,%s,%s,%s,%s)", [f'House {h} User',f'user{h.lower()}@hukufarm.com',hp('user123'),'user',i])

cur.execute("""CREATE TABLE maxweb_house_inputs (id INT AUTO_INCREMENT PRIMARY KEY, House_ID INT NOT NULL, Date DATE NOT NULL, Age INT, Feed DECIMAL(10,2), Pullet_Placed INT, Pullet_Mort INT DEFAULT 0, Pullet_Cull INT DEFAULT 0, Pullet_SexingError INT DEFAULT 0, Cockrel_Placed INT, Cockrel_Mort INT DEFAULT 0, Cockrel_Cull INT DEFAULT 0, Cockrel_SexingError INT DEFAULT 0, Created_At DATETIME DEFAULT CURRENT_TIMESTAMP, UNIQUE KEY (House_ID, Date), FOREIGN KEY (House_ID) REFERENCES maxweb_houses(House_ID) ON DELETE CASCADE) ENGINE=InnoDB""")

cur.execute("""CREATE TABLE maxweb_house_outputs (id INT AUTO_INCREMENT PRIMARY KEY, House_ID INT NOT NULL, Date DATE NOT NULL, Age INT, Hatching_Eggs INT DEFAULT 0, B_Grade INT DEFAULT 0, Mis_Shaped INT DEFAULT 0, Large_Eggs INT DEFAULT 0, Floor_Eggs INT DEFAULT 0, Small_Eggs INT DEFAULT 0, Chipped_Eggs INT DEFAULT 0, Cracked_Eggs INT DEFAULT 0, Bin_Eggs INT DEFAULT 0, Plastic_Dirty INT DEFAULT 0, Soft_Shelled INT DEFAULT 0, Egg_Weight_g DECIMAL(5,2), Created_At DATETIME DEFAULT CURRENT_TIMESTAMP, UNIQUE KEY (House_ID, Date), FOREIGN KEY (House_ID) REFERENCES maxweb_houses(House_ID) ON DELETE CASCADE) ENGINE=InnoDB""")

cur.execute("""CREATE TABLE maxweb_ross308_standards (id INT AUTO_INCREMENT PRIMARY KEY, Week_Production INT NOT NULL UNIQUE, Age_Days INT NOT NULL, Age_Weeks INT NOT NULL, Hen_Housed_Pct DECIMAL(5,2), Hen_Week_Pct DECIMAL(5,2), Eggs_Bird_Week DECIMAL(5,2), Eggs_Bird_Cum DECIMAL(6,2), HE_Bird_Week DECIMAL(5,2), HE_Bird_Cum DECIMAL(6,2), HE_Util_Weekly DECIMAL(5,2), HE_Util_Cum DECIMAL(5,2), Hatch_All_Eggs_Pct DECIMAL(5,2), Cum_Hatchability_Pct DECIMAL(5,2), Chicks_Week_HH DECIMAL(5,2), Cum_Chicks_HH DECIMAL(6,2), Egg_Weight_g DECIMAL(5,2), Egg_Mass_g DECIMAL(5,2)) ENGINE=InnoDB""")

ross = [(1,161,23,5.4,5.4,0.4,0.4,None,None,None,None,None,None,None,None,48.6,2.6),(2,168,24,22.8,22.9,1.6,2.0,1.0,1.0,64.9,52.5,70.5,70.5,0.7,0.7,50.3,11.5),(3,175,25,52.6,53.0,3.7,5.7,2.7,3.7,73.5,66.2,77.7,75.7,2.1,2.8,52.0,27.5),(4,182,26,73.6,74.2,5.2,10.8,4.5,8.3,88.2,76.7,80.6,78.4,3.7,6.5,53.5,39.7),(5,189,27,82.4,83.3,5.8,16.6,5.3,13.5,91.0,81.6,83.2,80.2,4.4,10.9,54.8,45.7),(6,196,28,86.4,87.5,6.1,22.6,5.7,19.2,93.4,84.8,85.3,81.7,4.8,15.7,56.1,49.1),(7,203,29,87.6,88.9,6.1,28.8,5.8,25.0,95.3,87.0,87.1,83.0,5.1,20.8,57.2,50.9),(8,210,30,86.7,88.1,6.1,34.8,5.8,30.9,95.8,88.6,88.2,84.0,5.1,25.9,58.2,51.3),(9,217,31,85.7,87.3,6.0,40.8,5.8,36.6,96.3,89.7,89.1,84.8,5.2,31.1,59.1,51.6),(10,224,32,84.7,86.5,5.9,46.8,5.7,42.4,96.8,90.6,89.4,85.4,5.1,36.2,59.9,51.8),(11,231,33,83.7,85.6,5.9,52.6,5.7,48.1,97.3,91.3,89.9,85.9,5.1,41.3,60.4,51.7),(12,238,34,82.6,84.7,5.8,58.4,5.6,53.7,97.3,91.9,90.3,86.4,5.1,46.4,61.0,51.7),(13,245,35,81.5,83.7,5.7,64.1,5.6,59.3,97.3,92.4,90.1,86.7,5.0,51.4,61.6,51.6),(14,252,36,80.4,82.8,5.6,69.8,5.5,64.8,97.6,92.8,89.9,87.0,4.9,56.3,62.1,51.4),(15,259,37,79.3,81.8,5.6,75.3,5.4,70.2,97.6,93.2,89.6,87.2,4.9,61.2,62.5,51.1),(16,266,38,78.2,80.8,5.5,80.8,5.3,75.5,97.6,93.5,89.3,87.4,4.8,66.0,62.9,50.8),(17,273,39,77.1,79.9,5.4,86.2,5.3,80.8,97.6,93.7,89.0,87.5,4.7,70.7,63.3,50.5),(18,280,40,76.0,78.9,5.3,91.5,5.2,86.0,97.7,94.0,88.5,87.5,4.6,75.3,63.7,50.2),(19,287,41,74.9,77.9,5.2,96.8,5.1,91.1,97.4,94.1,88.0,87.6,4.5,79.8,64.0,49.9),(20,294,42,73.7,76.8,5.2,101.9,5.0,96.1,97.4,94.3,87.5,87.6,4.4,84.2,64.4,49.5)]
for r in ross:
    cur.execute("INSERT INTO maxweb_ross308_standards (Week_Production,Age_Days,Age_Weeks,Hen_Housed_Pct,Hen_Week_Pct,Eggs_Bird_Week,Eggs_Bird_Cum,HE_Bird_Week,HE_Bird_Cum,HE_Util_Weekly,HE_Util_Cum,Hatch_All_Eggs_Pct,Cum_Hatchability_Pct,Chicks_Week_HH,Cum_Chicks_HH,Egg_Weight_g,Egg_Mass_g) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", r)

cur.execute("""CREATE TABLE maxweb_hatchery (id INT AUTO_INCREMENT PRIMARY KEY, House_ID INT NOT NULL, Date DATE NOT NULL, Week_Age INT, Eggs_Set INT DEFAULT 0, Eggs_Hatched INT DEFAULT 0, Chicks_Produced INT DEFAULT 0, Created_At DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (House_ID) REFERENCES maxweb_houses(House_ID) ON DELETE CASCADE) ENGINE=InnoDB""")

cur.execute("CREATE TABLE maxweb_dept (Dept_ID INT AUTO_INCREMENT PRIMARY KEY, Dept_Name VARCHAR(100) NOT NULL, Created_At DATETIME DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB")
cur.execute("CREATE TABLE maxweb_employee (Emp_ID INT AUTO_INCREMENT PRIMARY KEY, Emp_Name VARCHAR(100) NOT NULL, Dept_ID INT, Position VARCHAR(100), Hire_Date DATE, Salary DECIMAL(10,2), Created_At DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (Dept_ID) REFERENCES maxweb_dept(Dept_ID) ON DELETE SET NULL) ENGINE=InnoDB")

# House A Sample Data - First record has birds placed
print("Inserting House A sample data...")
cur.execute("INSERT INTO maxweb_house_inputs (House_ID,Date,Age,Pullet_Placed,Pullet_Mort,Cockrel_Placed,Cockrel_Mort) VALUES (1,'2022-04-25',23,1335,1,199,0)")

# Sample production data
data = [
("2022-06-17",30,107,21,1,3,0,0,0,1,9,0,0),("2022-06-18",30,157,28,0,7,0,0,0,3,16,2,0),("2022-06-19",30,172,25,7,4,0,1,1,1,4,18,0),
("2022-06-20",30,205,34,5,10,0,1,0,2,12,4,0),("2022-06-21",30,308,32,1,12,0,2,0,3,54,1,0),("2022-06-22",30,222,67,4,10,0,0,0,2,31,0,0),
("2022-06-23",30,256,84,7,14,0,0,1,4,19,0,0),("2022-06-24",31,350,60,4,12,15,1,4,5,0,2,0),("2022-06-25",31,363,49,6,17,25,1,2,1,0,2,0),
("2022-06-26",31,363,71,3,16,50,0,8,30,0,3,0),("2022-06-27",31,430,62,3,10,29,0,2,3,0,0,0),("2022-06-28",31,464,94,6,16,47,1,0,1,5,0,0),
("2022-06-29",31,501,82,4,24,39,1,0,0,4,1,0),("2022-06-30",31,522,75,1,21,84,0,0,0,4,0,0),("2022-07-01",32,544,156,9,18,32,2,2,1,1,1,0),
("2022-07-02",32,603,114,3,20,68,0,10,6,0,0,0),("2022-07-03",32,598,145,3,17,70,2,0,1,2,0,0),("2022-07-04",32,638,134,5,17,22,10,0,5,3,0,0),
("2022-07-05",32,714,143,9,27,81,0,2,1,0,0,0),("2022-07-06",32,792,78,8,28,45,0,3,4,0,3,0),("2022-07-07",33,783,91,3,24,34,2,0,0,3,0,0),
("2022-07-08",33,827,96,6,18,28,1,0,5,8,0,0),("2022-07-09",33,866,71,5,18,41,0,6,3,0,1,0),("2022-07-10",33,870,103,9,25,19,1,1,1,8,0,0),
("2022-07-11",33,901,73,7,12,38,0,5,7,0,0,0),("2022-07-12",33,942,48,7,32,57,1,0,5,2,0,0),("2022-07-13",33,914,92,5,28,45,1,0,10,19,0,0),
("2022-07-14",34,951,82,9,25,34,2,0,3,9,1,0),("2022-07-15",34,941,78,8,29,28,3,0,0,2,0,0),("2022-07-16",34,967,65,14,20,34,0,5,4,0,0,0),
("2022-07-17",34,957,52,8,32,44,0,5,1,0,1,0),("2022-07-18",34,983,58,6,46,33,1,0,3,5,7,0),("2022-07-19",34,992,65,14,34,46,0,2,3,0,3,0),
("2022-07-20",34,981,78,13,36,45,2,0,10,3,1,0),("2022-07-21",34,918,83,12,26,45,0,2,0,0,5,0),("2022-07-22",34,983,84,7,32,28,2,0,0,2,1,0),
("2022-07-23",35,1002,98,9,27,42,0,5,3,0,0,0),("2022-07-24",35,993,46,6,29,47,3,0,4,6,0,0),("2022-07-25",35,1029,71,8,28,30,2,0,2,4,0,0),
("2022-07-26",35,1020,53,10,32,28,0,19,5,0,0,0),("2022-07-27",35,1015,74,13,21,34,3,5,1,3,1,0),("2022-07-28",35,1022,56,9,32,31,1,0,3,6,0,0),
("2022-08-01",36,980,104,11,24,35,1,0,9,5,0,0),("2022-08-05",37,1020,63,14,24,23,2,0,5,2,0,0),("2022-08-10",38,1071,27,11,31,19,1,0,1,9,0,0),
("2022-08-15",39,1037,63,10,29,11,0,10,6,0,0,0),("2022-08-20",40,1084,43,7,15,0,1,0,18,7,0,0),("2022-08-25",40,1041,72,14,33,4,0,7,7,0,0,0),
("2022-09-01",41,1065,67,8,15,3,2,0,6,4,0,0),("2022-09-05",42,1020,71,9,25,5,1,0,11,4,0,0),("2022-09-10",43,1047,63,8,15,6,1,0,6,9,0,0),
("2022-09-15",43,1006,91,26,24,6,1,0,4,4,0,0),("2022-09-20",44,1020,85,12,14,4,0,0,0,5,0,0),("2022-09-25",45,1016,71,19,10,2,1,0,14,6,0,0),
("2022-09-30",46,1034,79,7,21,0,2,0,0,6,0,0)
]

for d in data:
    cur.execute("INSERT INTO maxweb_house_outputs (House_ID,Date,Age,Hatching_Eggs,B_Grade,Mis_Shaped,Large_Eggs,Floor_Eggs,Small_Eggs,Chipped_Eggs,Cracked_Eggs,Bin_Eggs,Plastic_Dirty,Soft_Shelled) VALUES (1,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", d)

conn.close()
print("\nSetup complete!")
print("Admin: admin@hukufarm.com / admin123")
print("House A User: usera@hukufarm.com / user123")
