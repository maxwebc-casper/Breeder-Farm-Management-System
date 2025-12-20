from baseObject import baseObject
import hashlib

class user(baseObject):
    def __init__(self):
        self.setup()
        self.roles = [{'value': 'admin', 'text': 'Admin'}, {'value': 'user', 'text': 'User'}]
    
    def hashPassword(self, pw):
        pw = 'fn607' + pw
        return hashlib.md5(pw.encode('utf-8')).hexdigest()
    
    def role_list(self):
        rl = []
        for item in self.roles:
            rl.append(item['value'])
        return rl
    
    def verify_new(self):
        self.errors = []
        
        if not self.data[0].get('name'):
            self.errors.append('Name is required.')
        
        if '@' not in str(self.data[0].get('email', '')):
            self.errors.append('Email must contain @')
        
        u = user()
        u.getByField('email', self.data[0].get('email'))
        if len(u.data) > 0:
            self.errors.append(f"Email address is already in use. ({self.data[0]['email']})")
        
        if len(str(self.data[0].get('password', ''))) < 3:
            self.errors.append('Password should be greater than 3 chars.')
        
        if self.data[0].get('password') != self.data[0].get('password2'):
            self.errors.append('Retyped password must match.')
        
        if self.data[0].get('role') not in self.role_list():
            self.errors.append(f"Role must be one of {self.role_list()}")
        
        if len(self.errors) == 0:
            self.data[0]['password'] = self.hashPassword(self.data[0]['password'])
            if 'password2' in self.data[0]:
                del self.data[0]['password2']
            return True
        else:
            return False
    
    def verify_update(self):
        self.errors = []
        
        if not self.data[0].get('name'):
            self.errors.append('Name is required.')
        
        if '@' not in str(self.data[0].get('email', '')):
            self.errors.append('Email must contain @')
        
        u = user()
        u.getByField('email', self.data[0].get('email'))
        if len(u.data) > 0 and u.data[0][u.pk] != self.data[0][self.pk]:
            self.errors.append(f"Email address is already in use. ({self.data[0]['email']})")
        
        # Only validate password if password2 is provided (meaning user wants to change it)
        if 'password2' in self.data[0].keys() and len(str(self.data[0].get('password2', ''))) > 0:
            if len(str(self.data[0].get('password', ''))) < 3:
                self.errors.append('Password should be greater than 3 chars.')
            if self.data[0].get('password') != self.data[0].get('password2'):
                self.errors.append('Retyped password must match.')
            if len(self.errors) == 0:
                self.data[0]['password'] = self.hashPassword(self.data[0]['password'])
        else:
            # Don't update password
            if 'password' in self.data[0]:
                del self.data[0]['password']
        
        if 'password2' in self.data[0]:
            del self.data[0]['password2']
        
        if self.data[0].get('role') not in self.role_list():
            self.errors.append(f"Role must be one of {self.role_list()}")
        
        if len(self.errors) == 0:
            return True
        else:
            return False
    
    def tryLogin(self, un, pw):
        pw = self.hashPassword(pw)
        self.data = []
        sql = f'''SELECT u.*, h.House_Name FROM `{self.tn}` u 
                  LEFT JOIN `maxweb_houses` h ON u.House_ID = h.House_ID
                  WHERE u.`email` = %s AND u.`password` = %s;'''
        self.cur.execute(sql, [un, pw])
        for row in self.cur:
            self.data.append(row)
        if len(self.data) == 1:
            return True
        return False
    
    def getAll(self, order=''):
        self.data = []
        sql = f'''SELECT u.*, h.House_Name FROM `{self.tn}` u 
                  LEFT JOIN `maxweb_houses` h ON u.House_ID = h.House_ID'''
        if order != '':
            sql += f' ORDER BY {order};'
        else:
            sql += ' ORDER BY u.uid;'
        self.cur.execute(sql)
        for row in self.cur:
            self.data.append(row)
    
    def getById(self, id):
        self.data = []
        sql = f'''SELECT u.*, h.House_Name FROM `{self.tn}` u 
                  LEFT JOIN `maxweb_houses` h ON u.House_ID = h.House_ID
                  WHERE u.`{self.pk}` = %s;'''
        self.cur.execute(sql, [id])
        for row in self.cur:
            self.data.append(row)
