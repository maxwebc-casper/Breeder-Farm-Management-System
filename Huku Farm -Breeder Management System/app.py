from flask import Flask, render_template, request, session, redirect, url_for, send_from_directory, jsonify
from flask_session import Session
from datetime import timedelta
from user import user
from houses import houses
from house_inputs import house_inputs
from house_outputs import house_outputs
from hatchery import hatchery
from ross308_standards import ross308_standards
from employee import employee
from dept import dept
import time

app = Flask(__name__, static_url_path='')

app.config['SECRET_KEY'] = 'huku_farm_secret_key_2024'
app.config['SESSION_PERMANENT'] = True
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=5)
sess = Session()
sess.init_app(app)

# Context processor - makes 'me' available in all templates automatically
@app.context_processor
def inject_user():
    return dict(me=session.get('user'))

# Session check function
def checkSession():
    if 'active' in session.keys():
        timeSinceAct = time.time() - session['active']
        if timeSinceAct > 3600:  # 1 hour timeout
            session['msg'] = 'Your session has timed out.'
            return False
        else:
            session['active'] = time.time()
            return True
    else:
        return False

def isAdmin():
    return session.get('user', {}).get('role') == 'admin'

def getUserHouseID():
    if isAdmin():
        return None
    return session.get('user', {}).get('House_ID')

def getAccessibleHouseIDs():
    if isAdmin():
        h = houses()
        h.getAll()
        return [row['House_ID'] for row in h.data]
    else:
        house_id = getUserHouseID()
        return [house_id] if house_id else []

# ========== ROUTES ==========

@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    un = request.form.get('email')
    pw = request.form.get('password')
    
    if un is not None and pw is not None:
        u = user()
        if u.tryLogin(un, pw):
            session['user'] = u.data[0]
            session['active'] = time.time()
            return redirect('/main')
        else:
            return render_template('login.html', msg='Incorrect email or password.')
    
    return render_template('login.html', msg='Welcome back')

@app.route('/logout', methods=['GET', 'POST'])
def logout():
    if session.get('user') is not None:
        del session['user']
    if session.get('active') is not None:
        del session['active']
    return render_template('login.html', msg='You have logged out.')

@app.route('/main')
def main():
    if checkSession() == False:
        return redirect('/login')
    return render_template('main.html')

# ========== USERS ==========
@app.route('/users/manage', methods=['GET', 'POST'])
def manage_user():
    if checkSession() == False:
        return redirect('/login')
    if not isAdmin():
        return render_template('ok_dialog.html', msg='Admin only.')
    
    o = user()
    h = houses()
    h.getAll()
    o.houses = h.data
    
    action = request.args.get('action')
    pkval = request.args.get('pkval')
    
    if action is not None and action == 'delete':
        if str(pkval) == str(session['user']['uid']):
            return render_template('ok_dialog.html', msg='Cannot delete yourself.')
        o.deleteById(pkval)
        return render_template('ok_dialog.html', msg=f"User {pkval} deleted.")
    
    if action is not None and action == 'insert':
        d = {
            'name': request.form.get('name'),
            'email': request.form.get('email'),
            'role': request.form.get('role'),
            'password': request.form.get('password'),
            'password2': request.form.get('password2'),
            'House_ID': request.form.get('House_ID') or None
        }
        o.set(d)
        if o.verify_new():
            o.insert()
            return render_template('ok_dialog.html', msg=f"User {o.data[0][o.pk]} added.")
        else:
            return render_template('users/add.html', obj=o)
    
    if action is not None and action == 'update':
        o.getById(pkval)
        o.data[0]['name'] = request.form.get('name')
        o.data[0]['email'] = request.form.get('email')
        o.data[0]['role'] = request.form.get('role')
        o.data[0]['password'] = request.form.get('password')
        o.data[0]['password2'] = request.form.get('password2')
        o.data[0]['House_ID'] = request.form.get('House_ID') or None
        if o.verify_update():
            o.update()
            return render_template('ok_dialog.html', msg='User updated.')
        else:
            return render_template('users/manage.html', obj=o)
    
    if pkval is None:
        o.getAll()
        return render_template('users/list.html', obj=o)
    
    if pkval == 'new':
        o.createBlank()
        return render_template('users/add.html', obj=o)
    else:
        o.getById(pkval)
        return render_template('users/manage.html', obj=o)

# ========== HOUSES ==========
@app.route('/houses/manage', methods=['GET', 'POST'])
def manage_house():
    if checkSession() == False:
        return redirect('/login')
    if not isAdmin():
        return render_template('ok_dialog.html', msg='Admin only.')
    
    o = houses()
    action = request.args.get('action')
    pkval = request.args.get('pkval')
    
    if action is not None and action == 'delete':
        o.deleteById(pkval)
        return render_template('ok_dialog.html', msg=f"House {pkval} deleted.")
    
    if action is not None and action == 'insert':
        d = {
            'House_Name': request.form.get('House_Name'),
            'Location': request.form.get('Location')
        }
        o.set(d)
        if o.verify_new():
            o.insert()
            return render_template('ok_dialog.html', msg=f"House {o.data[0][o.pk]} added.")
        else:
            return render_template('houses/add.html', obj=o)
    
    if action is not None and action == 'update':
        o.getById(pkval)
        o.data[0]['House_Name'] = request.form.get('House_Name')
        o.data[0]['Location'] = request.form.get('Location')
        if o.verify_update():
            o.update()
            return render_template('ok_dialog.html', msg='House updated.')
        else:
            return render_template('houses/manage.html', obj=o)
    
    if pkval is None:
        o.getAll()
        return render_template('houses/list.html', obj=o)
    
    if pkval == 'new':
        o.createBlank()
        return render_template('houses/add.html', obj=o)
    else:
        o.getById(pkval)
        return render_template('houses/manage.html', obj=o)

# ========== INPUTS ==========
@app.route('/inputs/manage', methods=['GET', 'POST'])
def manage_inputs():
    if checkSession() == False:
        return redirect('/login')
    
    o = house_inputs()
    h = houses()
    h.getAll()
    accessible_ids = getAccessibleHouseIDs()
    o.houses = [x for x in h.data if x['House_ID'] in accessible_ids]
    
    action = request.args.get('action')
    pkval = request.args.get('pkval')
    house_id = request.args.get('house_id')
    
    if action is not None and action == 'delete':
        if not isAdmin():
            return render_template('ok_dialog.html', msg='Admin only.')
        o.deleteById(pkval)
        return render_template('ok_dialog.html', msg=f"Record {pkval} deleted.")
    
    if action is not None and action == 'insert':
        house_id_form = int(request.form.get('House_ID'))
        if not isAdmin() and house_id_form not in accessible_ids:
            return render_template('ok_dialog.html', msg='Can only add to your house.')
        d = {
            'House_ID': house_id_form,
            'Date': request.form.get('Date'),
            'Age': request.form.get('Age') or None,
            'Feed': request.form.get('Feed') or None,
            'Pullet_Placed': request.form.get('Pullet_Placed') or None if isAdmin() else None,
            'Pullet_Mort': request.form.get('Pullet_Mort') or 0,
            'Pullet_Cull': request.form.get('Pullet_Cull') or 0,
            'Pullet_SexingError': request.form.get('Pullet_SexingError') or 0,
            'Cockrel_Placed': request.form.get('Cockrel_Placed') or None if isAdmin() else None,
            'Cockrel_Mort': request.form.get('Cockrel_Mort') or 0,
            'Cockrel_Cull': request.form.get('Cockrel_Cull') or 0,
            'Cockrel_SexingError': request.form.get('Cockrel_SexingError') or 0
        }
        o.set(d)
        if o.verify_new():
            o.insert()
            return render_template('ok_dialog.html', msg=f"Record {o.data[0][o.pk]} added.")
        else:
            return render_template('inputs/add.html', obj=o)
    
    if action is not None and action == 'update':
        o.getById(pkval)
        o.data[0]['House_ID'] = int(request.form.get('House_ID'))
        o.data[0]['Date'] = request.form.get('Date')
        o.data[0]['Age'] = request.form.get('Age') or None
        o.data[0]['Feed'] = request.form.get('Feed') or None
        if isAdmin():
            o.data[0]['Pullet_Placed'] = request.form.get('Pullet_Placed') or None
            o.data[0]['Cockrel_Placed'] = request.form.get('Cockrel_Placed') or None
        o.data[0]['Pullet_Mort'] = request.form.get('Pullet_Mort') or 0
        o.data[0]['Pullet_Cull'] = request.form.get('Pullet_Cull') or 0
        o.data[0]['Pullet_SexingError'] = request.form.get('Pullet_SexingError') or 0
        o.data[0]['Cockrel_Mort'] = request.form.get('Cockrel_Mort') or 0
        o.data[0]['Cockrel_Cull'] = request.form.get('Cockrel_Cull') or 0
        o.data[0]['Cockrel_SexingError'] = request.form.get('Cockrel_SexingError') or 0
        if o.verify_update():
            o.update()
            return render_template('ok_dialog.html', msg='Record updated.')
        else:
            return render_template('inputs/manage.html', obj=o)
    
    if pkval is None:
        if house_id:
            o.getByHouse(int(house_id))
        else:
            o.getAll(accessible_ids)
        return render_template('inputs/list.html', obj=o, selected_house=house_id)
    
    if pkval == 'new':
        o.createBlank()
        if not isAdmin():
            o.data[0]['House_ID'] = getUserHouseID()
        return render_template('inputs/add.html', obj=o)
    else:
        o.getById(pkval)
        return render_template('inputs/manage.html', obj=o)

# ========== OUTPUTS ==========
@app.route('/outputs/manage', methods=['GET', 'POST'])
def manage_outputs():
    if checkSession() == False:
        return redirect('/login')
    
    o = house_outputs()
    h = houses()
    h.getAll()
    accessible_ids = getAccessibleHouseIDs()
    o.houses = [x for x in h.data if x['House_ID'] in accessible_ids]
    
    action = request.args.get('action')
    pkval = request.args.get('pkval')
    house_id = request.args.get('house_id')
    
    if action is not None and action == 'delete':
        if not isAdmin():
            return render_template('ok_dialog.html', msg='Admin only.')
        o.deleteById(pkval)
        return render_template('ok_dialog.html', msg=f"Record {pkval} deleted.")
    
    if action is not None and action == 'insert':
        house_id_form = int(request.form.get('House_ID'))
        if not isAdmin() and house_id_form not in accessible_ids:
            return render_template('ok_dialog.html', msg='Can only add to your house.')
        d = {
            'House_ID': house_id_form,
            'Date': request.form.get('Date'),
            'Age': request.form.get('Age') or None,
            'Hatching_Eggs': request.form.get('Hatching_Eggs') or 0,
            'B_Grade': request.form.get('B_Grade') or 0,
            'Mis_Shaped': request.form.get('Mis_Shaped') or 0,
            'Large_Eggs': request.form.get('Large_Eggs') or 0,
            'Floor_Eggs': request.form.get('Floor_Eggs') or 0,
            'Small_Eggs': request.form.get('Small_Eggs') or 0,
            'Chipped_Eggs': request.form.get('Chipped_Eggs') or 0,
            'Cracked_Eggs': request.form.get('Cracked_Eggs') or 0,
            'Bin_Eggs': request.form.get('Bin_Eggs') or 0,
            'Plastic_Dirty': request.form.get('Plastic_Dirty') or 0,
            'Soft_Shelled': request.form.get('Soft_Shelled') or 0,
            'Egg_Weight_g': request.form.get('Egg_Weight_g') or None
        }
        o.set(d)
        if o.verify_new():
            o.insert()
            return render_template('ok_dialog.html', msg=f"Record {o.data[0][o.pk]} added.")
        else:
            return render_template('outputs/add.html', obj=o)
    
    if action is not None and action == 'update':
        o.getById(pkval)
        o.data[0]['House_ID'] = int(request.form.get('House_ID'))
        o.data[0]['Date'] = request.form.get('Date')
        o.data[0]['Age'] = request.form.get('Age') or None
        o.data[0]['Hatching_Eggs'] = request.form.get('Hatching_Eggs') or 0
        o.data[0]['B_Grade'] = request.form.get('B_Grade') or 0
        o.data[0]['Mis_Shaped'] = request.form.get('Mis_Shaped') or 0
        o.data[0]['Large_Eggs'] = request.form.get('Large_Eggs') or 0
        o.data[0]['Floor_Eggs'] = request.form.get('Floor_Eggs') or 0
        o.data[0]['Small_Eggs'] = request.form.get('Small_Eggs') or 0
        o.data[0]['Chipped_Eggs'] = request.form.get('Chipped_Eggs') or 0
        o.data[0]['Cracked_Eggs'] = request.form.get('Cracked_Eggs') or 0
        o.data[0]['Bin_Eggs'] = request.form.get('Bin_Eggs') or 0
        o.data[0]['Plastic_Dirty'] = request.form.get('Plastic_Dirty') or 0
        o.data[0]['Soft_Shelled'] = request.form.get('Soft_Shelled') or 0
        o.data[0]['Egg_Weight_g'] = request.form.get('Egg_Weight_g') or None
        if o.verify_update():
            o.update()
            return render_template('ok_dialog.html', msg='Record updated.')
        else:
            return render_template('outputs/manage.html', obj=o)
    
    if pkval is None:
        if house_id:
            o.getByHouse(int(house_id))
        else:
            o.getAll(accessible_ids)
        return render_template('outputs/list.html', obj=o, selected_house=house_id)
    
    if pkval == 'new':
        o.createBlank()
        if not isAdmin():
            o.data[0]['House_ID'] = getUserHouseID()
        return render_template('outputs/add.html', obj=o)
    else:
        o.getById(pkval)
        return render_template('outputs/manage.html', obj=o)

# ========== HATCHERY ==========
@app.route('/hatchery/manage', methods=['GET', 'POST'])
def manage_hatchery():
    if checkSession() == False:
        return redirect('/login')
    
    o = hatchery()
    h = houses()
    h.getAll()
    o.houses = h.data
    
    action = request.args.get('action')
    pkval = request.args.get('pkval')
    
    if action is not None and action == 'delete':
        if not isAdmin():
            return render_template('ok_dialog.html', msg='Admin only.')
        o.deleteById(pkval)
        return render_template('ok_dialog.html', msg=f"Record {pkval} deleted.")
    
    if action is not None and action == 'insert':
        if not isAdmin():
            return render_template('ok_dialog.html', msg='Admin only.')
        d = {
            'Hatchery_ID': request.form.get('Hatchery_ID'),
            'Date': request.form.get('Date'),
            'Week_Age': request.form.get('Week_Age') or None,
            'House_ID': request.form.get('House_ID') or None,
            'Eggs_Received': request.form.get('Eggs_Received') or 0,
            'Eggs_Set': request.form.get('Eggs_Set') or 0,
            'Eggs_Fertile': request.form.get('Eggs_Fertile') or 0,
            'Eggs_Hatched': request.form.get('Eggs_Hatched') or 0,
            'Chicks_Produced': request.form.get('Chicks_Produced') or 0,
            'Notes': request.form.get('Notes')
        }
        o.set(d)
        if o.verify_new():
            o.insert()
            return render_template('ok_dialog.html', msg=f"Record {o.data[0][o.pk]} added.")
        else:
            return render_template('hatchery/add.html', obj=o)
    
    if action is not None and action == 'update':
        o.getById(pkval)
        o.data[0]['Hatchery_ID'] = request.form.get('Hatchery_ID')
        o.data[0]['Date'] = request.form.get('Date')
        o.data[0]['Week_Age'] = request.form.get('Week_Age') or None
        o.data[0]['House_ID'] = request.form.get('House_ID') or None
        o.data[0]['Eggs_Received'] = request.form.get('Eggs_Received') or 0
        o.data[0]['Eggs_Set'] = request.form.get('Eggs_Set') or 0
        o.data[0]['Eggs_Fertile'] = request.form.get('Eggs_Fertile') or 0
        o.data[0]['Eggs_Hatched'] = request.form.get('Eggs_Hatched') or 0
        o.data[0]['Chicks_Produced'] = request.form.get('Chicks_Produced') or 0
        o.data[0]['Notes'] = request.form.get('Notes')
        if o.verify_update():
            o.update()
            return render_template('ok_dialog.html', msg='Record updated.')
        else:
            return render_template('hatchery/manage.html', obj=o)
    
    if pkval is None:
        o.getAll()
        return render_template('hatchery/list.html', obj=o)
    
    if pkval == 'new':
        if not isAdmin():
            return render_template('ok_dialog.html', msg='Admin only.')
        o.createBlank()
        return render_template('hatchery/add.html', obj=o)
    else:
        o.getById(pkval)
        return render_template('hatchery/manage.html', obj=o)

# ========== EMPLOYEE ==========
@app.route('/employee/manage', methods=['GET', 'POST'])
def manage_employee():
    if checkSession() == False:
        return redirect('/login')
    if not isAdmin():
        return render_template('ok_dialog.html', msg='Admin only.')
    
    o = employee()
    d = dept()
    d.getAll()
    o.depts = d.data
    
    action = request.args.get('action')
    pkval = request.args.get('pkval')
    
    if action is not None and action == 'delete':
        o.deleteById(pkval)
        return render_template('ok_dialog.html', msg=f"Employee {pkval} deleted.")
    
    if action is not None and action == 'insert':
        data = {
            'Emp_Name': request.form.get('Emp_Name'),
            'Dept_ID': request.form.get('Dept_ID') or None,
            'Position': request.form.get('Position'),
            'Hire_Date': request.form.get('Hire_Date') or None,
            'Salary': request.form.get('Salary') or None
        }
        o.set(data)
        if o.verify_new():
            o.insert()
            return render_template('ok_dialog.html', msg=f"Employee {o.data[0][o.pk]} added.")
        else:
            return render_template('employee/add.html', obj=o)
    
    if action is not None and action == 'update':
        o.getById(pkval)
        o.data[0]['Emp_Name'] = request.form.get('Emp_Name')
        o.data[0]['Dept_ID'] = request.form.get('Dept_ID') or None
        o.data[0]['Position'] = request.form.get('Position')
        o.data[0]['Hire_Date'] = request.form.get('Hire_Date') or None
        o.data[0]['Salary'] = request.form.get('Salary') or None
        if o.verify_update():
            o.update()
            return render_template('ok_dialog.html', msg='Employee updated.')
        else:
            return render_template('employee/manage.html', obj=o)
    
    if pkval is None:
        o.getAll()
        return render_template('employee/list.html', obj=o)
    
    if pkval == 'new':
        o.createBlank()
        return render_template('employee/add.html', obj=o)
    else:
        o.getById(pkval)
        return render_template('employee/manage.html', obj=o)

# ========== DEPT ==========
@app.route('/dept/manage', methods=['GET', 'POST'])
def manage_dept():
    if checkSession() == False:
        return redirect('/login')
    if not isAdmin():
        return render_template('ok_dialog.html', msg='Admin only.')
    
    o = dept()
    action = request.args.get('action')
    pkval = request.args.get('pkval')
    
    if action is not None and action == 'delete':
        o.deleteById(pkval)
        return render_template('ok_dialog.html', msg=f"Department {pkval} deleted.")
    
    if action is not None and action == 'insert':
        data = {'Dept_Name': request.form.get('Dept_Name')}
        o.set(data)
        if o.verify_new():
            o.insert()
            return render_template('ok_dialog.html', msg=f"Department {o.data[0][o.pk]} added.")
        else:
            return render_template('dept/add.html', obj=o)
    
    if action is not None and action == 'update':
        o.getById(pkval)
        o.data[0]['Dept_Name'] = request.form.get('Dept_Name')
        if o.verify_update():
            o.update()
            return render_template('ok_dialog.html', msg='Department updated.')
        else:
            return render_template('dept/manage.html', obj=o)
    
    if pkval is None:
        o.getAll()
        return render_template('dept/list.html', obj=o)
    
    if pkval == 'new':
        o.createBlank()
        return render_template('dept/add.html', obj=o)
    else:
        o.getById(pkval)
        return render_template('dept/manage.html', obj=o)

# ========== CHARTS ==========
@app.route('/charts')
def charts():
    if checkSession() == False:
        return redirect('/login')
    
    h = houses()
    h.getAll()
    accessible_ids = getAccessibleHouseIDs()
    available_houses = [x for x in h.data if x['House_ID'] in accessible_ids]
    
    metrics = [
        {'value': 'Hen_Housed_Pct', 'label': 'Hen Housed %'},
        {'value': 'Eggs_Bird_Cum', 'label': 'Eggs/Bird Cumulative'},
        {'value': 'HE_Bird_Cum', 'label': 'HE/Bird Cumulative'},
        {'value': 'HE_Util_Cum', 'label': 'HE Utilization %'},
        {'value': 'Egg_Weight_g', 'label': 'Egg Weight (g)'},
        {'value': 'Egg_Mass_g', 'label': 'Egg Mass (g)'},
    ]
    return render_template('charts.html', houses=available_houses, metrics=metrics)

@app.route('/api/chart-data')
def api_chart_data():
    if checkSession() == False:
        return jsonify({'error': 'Unauthorized'}), 401
    
    house_id = request.args.get('house_id', '')
    metric = request.args.get('metric', 'Hen_Housed_Pct')
    
    accessible_ids = getAccessibleHouseIDs()
    if house_id and house_id != 'ALL':
        filter_ids = [int(house_id)] if int(house_id) in accessible_ids else []
    else:
        filter_ids = accessible_ids
    
    ho = house_outputs()
    raw = []
    for hid in filter_ids:
        ho.getByHouse(hid)
        for r in ho.data:
            if r.get('Age') and r.get(metric) is not None:
                raw.append({'house': r['House_Name'], 'week': r['Age'], 'value': r[metric]})
    
    weeks = sorted(set(d['week'] for d in raw))
    houses_data = {}
    for d in raw:
        h = d['house']
        if h not in houses_data:
            houses_data[h] = {}
        if d['week'] not in houses_data[h]:
            houses_data[h][d['week']] = []
        houses_data[h][d['week']].append(d['value'])
    
    for h in houses_data:
        for w in houses_data[h]:
            vals = houses_data[h][w]
            houses_data[h][w] = round(sum(vals)/len(vals), 2) if vals else None
    
    colors = ['#0066cc', '#cc6600', '#00cc66', '#cc0066', '#6600cc', '#66cc00']
    datasets = []
    for i, h in enumerate(houses_data):
        datasets.append({
            'label': h,
            'data': [houses_data[h].get(w) for w in weeks],
            'borderColor': colors[i % len(colors)],
            'fill': False
        })
    
    # Add Ross 308 standard line
    rs = ross308_standards()
    rs.getAll()
    std = {r['Age_Weeks']: r.get(metric) for r in rs.data if r.get(metric)}
    if std:
        datasets.append({
            'label': 'Ross 308 Standard',
            'data': [float(std.get(w)) if std.get(w) else None for w in weeks],
            'borderColor': '#999999',
            'borderDash': [5, 5],
            'fill': False
        })
    
    return jsonify({
        'labels': [f"Week {w}" for w in weeks],
        'datasets': datasets
    })

# Static files
@app.route('/static/<path:path>')
def send_static(path):
    return send_from_directory('static', path)

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True)
