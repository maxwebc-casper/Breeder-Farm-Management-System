# Huku Farm - Breeder Management System

## Group Members
- [Your Name Here]
- [Partner Name Here]

---

## Application Purpose

Huku Farm is a web-based **Breeder Poultry Management System** designed to track and analyze production data for breeder chicken houses. The system enables farm managers and house operators to:

- **Track Daily Inputs**: Record feed consumption, mortality (pullets & cockrels), culling, and sexing errors
- **Monitor Egg Production**: Log daily egg counts across 11 categories (Hatching Eggs, B-Grade, Floor Eggs, etc.)
- **Manage Hatchery Operations**: Track eggs set, fertility, hatch rates, and chick production
- **Visualize Performance**: Compare actual production against Ross 308 industry standards via interactive charts
- **Role-Based Access**: Admins manage all houses; Users only access their assigned house

The system calculates key performance indicators including:
- **Hen Housed %** - Daily production rate per hen housed
- **Eggs/Bird Cumulative** - Running total eggs per bird
- **HE Utilization %** - Hatching egg percentage of total production

---

## User Roles & Credentials

| Role | Purpose | Email | Password |
|------|---------|-------|----------|
| **Admin** | Full access: manage users, houses, all data, view all reports | admin@hukufarm.com | admin123 |
| **User (House A)** | Can only view/add data for House A | usera@hukufarm.com | user123 |
| **User (House B)** | Can only view/add data for House B | userb@hukufarm.com | user123 |
| **User (House C)** | Can only view/add data for House C | userc@hukufarm.com | user123 |

### Role Permissions

| Feature | Admin | User |
|---------|-------|------|
| View own house data | ✅ | ✅ |
| Add records to own house | ✅ | ✅ |
| View all houses data | ✅ | ❌ |
| Set Pullet/Cockrel Placed | ✅ | ❌ |
| Delete records | ✅ | ❌ |
| Manage Users | ✅ | ❌ |
| Manage Houses | ✅ | ❌ |
| Manage Employees/Depts | ✅ | ❌ |

---

## Relational Schema

```
┌─────────────────┐       ┌─────────────────────┐
│  maxweb_houses  │       │    maxweb_users     │
├─────────────────┤       ├─────────────────────┤
│ House_ID (PK)   │◄──┐   │ uid (PK)            │
│ House_Name      │   │   │ name                │
│ Location        │   │   │ email               │
└─────────────────┘   │   │ password            │
        │             │   │ role                │
        │             └───│ House_ID (FK)       │
        │                 └─────────────────────┘
        │
        ▼
┌─────────────────────┐   ┌─────────────────────┐
│ maxweb_house_inputs │   │ maxweb_house_outputs│
├─────────────────────┤   ├─────────────────────┤
│ id (PK)             │   │ id (PK)             │
│ House_ID (FK)       │   │ House_ID (FK)       │
│ Date                │   │ Date                │
│ Age                 │   │ Age                 │
│ Feed                │   │ Hatching_Eggs       │
│ Pullet_Placed       │   │ B_Grade             │
│ Pullet_Mort         │   │ Mis_Shaped          │
│ Pullet_Cull         │   │ Large_Eggs          │
│ Pullet_SexingError  │   │ Floor_Eggs          │
│ Cockrel_Placed      │   │ Small_Eggs          │
│ Cockrel_Mort        │   │ Chipped_Eggs        │
│ Cockrel_Cull        │   │ Cracked_Eggs        │
│ Cockrel_SexingError │   │ Bin_Eggs            │
└─────────────────────┘   │ Plastic_Dirty       │
                          │ Soft_Shelled        │
                          │ Egg_Weight_g        │
                          └─────────────────────┘

┌─────────────────────┐   ┌─────────────────────┐
│  maxweb_hatchery    │   │maxweb_ross308_stds  │
├─────────────────────┤   ├─────────────────────┤
│ id (PK)             │   │ id (PK)             │
│ Hatchery_ID         │   │ Age_Weeks           │
│ Date                │   │ Hen_Housed_Pct      │
│ Week_Age            │   │ Eggs_Bird_Cum       │
│ House_ID (FK)       │   │ HE_Bird_Cum         │
│ Eggs_Received       │   │ HE_Util_Cum         │
│ Eggs_Set            │   │ Egg_Weight_g        │
│ Eggs_Fertile        │   └─────────────────────┘
│ Eggs_Hatched        │
│ Chicks_Produced     │   ┌─────────────────────┐
│ Notes               │   │   maxweb_dept       │
└─────────────────────┘   ├─────────────────────┤
                          │ Dept_ID (PK)        │
┌─────────────────────┐   │ Dept_Name           │
│  maxweb_employee    │   └─────────────────────┘
├─────────────────────┤            │
│ Emp_ID (PK)         │            │
│ Emp_Name            │            │
│ Dept_ID (FK)────────┼────────────┘
│ Position            │
│ Hire_Date           │
│ Salary              │
└─────────────────────┘
```

---

## Analytical Queries

### 1. Weekly Production Summary by House
```sql
SELECT 
    h.House_Name,
    o.Age as Week,
    SUM(o.Hatching_Eggs) as Total_HE,
    SUM(o.Hatching_Eggs + o.B_Grade + o.Mis_Shaped + o.Large_Eggs + 
        o.Floor_Eggs + o.Small_Eggs + o.Chipped_Eggs + o.Cracked_Eggs + 
        o.Bin_Eggs + o.Plastic_Dirty + o.Soft_Shelled) as Total_Eggs,
    ROUND(AVG(o.Egg_Weight_g), 2) as Avg_Egg_Weight
FROM maxweb_house_outputs o
JOIN maxweb_houses h ON o.House_ID = h.House_ID
GROUP BY h.House_Name, o.Age
ORDER BY h.House_Name, o.Age;
```

### 2. Mortality Rate by House
```sql
SELECT 
    h.House_Name,
    MAX(i.Pullet_Placed) as Pullets_Placed,
    SUM(i.Pullet_Mort) as Total_Pullet_Mortality,
    ROUND(SUM(i.Pullet_Mort) / MAX(i.Pullet_Placed) * 100, 2) as Mortality_Pct
FROM maxweb_house_inputs i
JOIN maxweb_houses h ON i.House_ID = h.House_ID
GROUP BY h.House_Name;
```

### 3. Hen Housed Percentage Calculation
```sql
SELECT 
    h.House_Name,
    o.Date,
    o.Age,
    (o.Hatching_Eggs + o.B_Grade + o.Mis_Shaped + o.Large_Eggs + 
     o.Floor_Eggs + o.Small_Eggs + o.Chipped_Eggs + o.Cracked_Eggs + 
     o.Bin_Eggs + o.Plastic_Dirty + o.Soft_Shelled) as Total_Eggs,
    (SELECT MAX(Pullet_Placed) - SUM(Pullet_Mort) - SUM(Pullet_Cull) - SUM(Pullet_SexingError)
     FROM maxweb_house_inputs 
     WHERE House_ID = o.House_ID AND Date <= o.Date) as Hens_Remaining,
    ROUND((o.Hatching_Eggs + o.B_Grade + o.Mis_Shaped + o.Large_Eggs + 
           o.Floor_Eggs + o.Small_Eggs + o.Chipped_Eggs + o.Cracked_Eggs + 
           o.Bin_Eggs + o.Plastic_Dirty + o.Soft_Shelled) / 
          (SELECT MAX(Pullet_Placed) - SUM(Pullet_Mort) - SUM(Pullet_Cull) - SUM(Pullet_SexingError)
           FROM maxweb_house_inputs 
           WHERE House_ID = o.House_ID AND Date <= o.Date) * 100, 2) as Hen_Housed_Pct
FROM maxweb_house_outputs o
JOIN maxweb_houses h ON o.House_ID = h.House_ID
ORDER BY o.Date;
```

### 4. Hatchery Performance Summary
```sql
SELECT 
    ht.Hatchery_ID,
    h.House_Name as Source_House,
    SUM(ht.Eggs_Set) as Total_Eggs_Set,
    SUM(ht.Chicks_Produced) as Total_Chicks,
    ROUND(SUM(ht.Chicks_Produced) / SUM(ht.Eggs_Set) * 100, 2) as Hatch_Rate_Pct,
    ROUND(SUM(ht.Eggs_Fertile) / SUM(ht.Eggs_Set) * 100, 2) as Fertility_Pct
FROM maxweb_hatchery ht
LEFT JOIN maxweb_houses h ON ht.House_ID = h.House_ID
GROUP BY ht.Hatchery_ID, h.House_Name;
```

### 5. Actual vs Ross 308 Standard Comparison
```sql
SELECT 
    o.Age as Week,
    h.House_Name,
    ROUND(SUM(o.Hatching_Eggs + o.B_Grade + o.Mis_Shaped + o.Large_Eggs + 
              o.Floor_Eggs + o.Small_Eggs + o.Chipped_Eggs + o.Cracked_Eggs + 
              o.Bin_Eggs + o.Plastic_Dirty + o.Soft_Shelled) / 
          (SELECT MAX(Pullet_Placed) FROM maxweb_house_inputs WHERE House_ID = o.House_ID) * 100, 2) as Actual_Hen_Housed_Pct,
    r.Hen_Housed_Pct as Standard_Hen_Housed_Pct,
    ROUND(SUM(o.Hatching_Eggs + o.B_Grade + o.Mis_Shaped + o.Large_Eggs + 
              o.Floor_Eggs + o.Small_Eggs + o.Chipped_Eggs + o.Cracked_Eggs + 
              o.Bin_Eggs + o.Plastic_Dirty + o.Soft_Shelled) / 
          (SELECT MAX(Pullet_Placed) FROM maxweb_house_inputs WHERE House_ID = o.House_ID) * 100, 2) - r.Hen_Housed_Pct as Variance
FROM maxweb_house_outputs o
JOIN maxweb_houses h ON o.House_ID = h.House_ID
LEFT JOIN maxweb_ross308_standards r ON o.Age = r.Age_Weeks
GROUP BY o.Age, h.House_Name, r.Hen_Housed_Pct
ORDER BY o.Age;
```

### 6. Employee Count by Department
```sql
SELECT 
    d.Dept_Name,
    COUNT(e.Emp_ID) as Employee_Count,
    ROUND(AVG(e.Salary), 2) as Avg_Salary
FROM maxweb_dept d
LEFT JOIN maxweb_employee e ON d.Dept_ID = e.Dept_ID
GROUP BY d.Dept_Name;
```

---

## Getting Started / Setup

### Prerequisites
- Python 3.8+
- MySQL Server
- pip packages: `flask`, `flask-session`, `pymysql`, `pyyaml`

### Installation Steps

1. **Clone/Extract the project**
   ```bash
   unzip huku_framework.zip
   cd huku_framework
   ```

2. **Install dependencies**
   ```bash
   pip install flask flask-session pymysql pyyaml
   ```

3. **Configure database connection**
   ```bash
   cp config.example.yml config.yml
   # Edit config.yml with your MySQL credentials
   ```

4. **Create database**
   ```sql
   CREATE DATABASE huku_farm;
   ```

5. **Initialize database tables and sample data**
   ```bash
   python setup_database.py
   ```
   
   Or use the SQL file:
   ```bash
   mysql -u root -p huku_farm < init.sql
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Access the application**
   - Open browser to: `http://localhost:5000`
   - Login with: `admin@hukufarm.com` / `admin123`

---

## Project Structure

```
huku_framework/
├── app.py                 # Main Flask application with routes
├── baseObject.py          # Base class for all models (CRUD operations)
├── config.example.yml     # Example configuration (copy to config.yml)
├── setup_database.py      # Database initialization script
├── init.sql               # SQL initialization file
├── .gitignore             # Git ignore file
├── README.md              # This file
│
├── Models/
│   ├── user.py            # User model with authentication
│   ├── houses.py          # Houses model
│   ├── house_inputs.py    # Daily inputs model
│   ├── house_outputs.py   # Egg production model
│   ├── hatchery.py        # Hatchery model
│   ├── ross308_standards.py # Industry standards model
│   ├── employee.py        # Employee model
│   └── dept.py            # Department model
│
├── static/
│   ├── style.css          # Application styles
│   └── background.png     # Background image
│
├── templates/
│   ├── base.html          # Base template
│   ├── loginbase.html     # Login base (no nav)
│   ├── login.html         # Login page
│   ├── main.html          # Main menu
│   ├── ok_dialog.html     # Success/error dialog
│   ├── charts.html        # Charts page
│   └── {module}/          # Module templates
│       ├── list.html      # List view
│       ├── add.html       # Add form
│       └── manage.html    # Edit form
│
└── data/
    ├── houses.csv         # Sample house data
    ├── ross308_standards.csv # Ross 308 standards
    └── sample_production.csv # Sample production data
```

---

## Framework Usage

This application follows the **baseObject pattern**:

- All models inherit from `baseObject.py`
- CRUD operations are inherited: `getAll()`, `getById()`, `insert()`, `update()`, `deleteById()`
- Fields and primary keys are auto-discovered via `DESC` query
- Table names are mapped in `config.yml`

### Adding a New Entity

1. Create model file (e.g., `newmodel.py`):
   ```python
   from baseObject import baseObject
   
   class newmodel(baseObject):
       def __init__(self):
           self.setup()
       
       def verify_new(self):
           self.errors = []
           # Add validation
           return len(self.errors) == 0
       
       def verify_update(self):
           return self.verify_new()
   ```

2. Add table mapping to `config.yml`:
   ```yaml
   tables:
     newmodel: maxweb_newmodel
   ```

3. Create route in `app.py` following existing patterns

4. Create templates in `templates/newmodel/`

---

## License

This project is for educational purposes.
