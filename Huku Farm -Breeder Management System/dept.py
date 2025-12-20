from baseObject import baseObject

class dept(baseObject):
    def __init__(self):
        self.setup()
    
    def verify_new(self):
        self.errors = []
        
        if not self.data[0].get('Dept_Name'):
            self.errors.append('Department name is required.')
        
        # Check uniqueness
        d = dept()
        d.getByField('Dept_Name', self.data[0].get('Dept_Name'))
        if len(d.data) > 0:
            self.errors.append('Department name already exists.')
        
        if len(self.errors) == 0:
            return True
        else:
            return False
    
    def verify_update(self):
        self.errors = []
        
        if not self.data[0].get('Dept_Name'):
            self.errors.append('Department name is required.')
        
        # Check uniqueness (excluding current record)
        d = dept()
        d.getByField('Dept_Name', self.data[0].get('Dept_Name'))
        if len(d.data) > 0 and d.data[0][d.pk] != self.data[0][self.pk]:
            self.errors.append('Department name already exists.')
        
        if len(self.errors) == 0:
            return True
        else:
            return False
