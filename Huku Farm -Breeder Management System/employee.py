from baseObject import baseObject

class employee(baseObject):
    def __init__(self):
        self.setup()
    
    def verify_new(self):
        self.errors = []
        
        if not self.data[0].get('Emp_Name'):
            self.errors.append('Employee name is required.')
        
        if len(self.errors) == 0:
            return True
        else:
            return False
    
    def verify_update(self):
        return self.verify_new()
    
    def getAll(self, order='Emp_ID'):
        self.data = []
        sql = f'''SELECT e.*, d.Dept_Name FROM `{self.tn}` e
                  LEFT JOIN `maxweb_dept` d ON e.Dept_ID = d.Dept_ID
                  ORDER BY {order};'''
        self.cur.execute(sql)
        for row in self.cur:
            self.data.append(row)
    
    def getById(self, id):
        self.data = []
        sql = f'''SELECT e.*, d.Dept_Name FROM `{self.tn}` e
                  LEFT JOIN `maxweb_dept` d ON e.Dept_ID = d.Dept_ID
                  WHERE e.`{self.pk}` = %s;'''
        self.cur.execute(sql, [id])
        for row in self.cur:
            self.data.append(row)
