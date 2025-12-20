from baseObject import baseObject

class houses(baseObject):
    def __init__(self):
        self.setup()
    
    def verify_new(self):
        self.errors = []
        
        if not self.data[0].get('House_Name'):
            self.errors.append('House Name is required.')
        
        
        h = houses()
        h.getByField('House_Name', self.data[0].get('House_Name'))
        if len(h.data) > 0:
            self.errors.append(f"House name already exists.")
        
        if len(self.errors) == 0:
            return True
        else:
            return False
    
    def verify_update(self):
        self.errors = []
        
        if not self.data[0].get('House_Name'):
            self.errors.append('House Name is required.')
        
        
        h = houses()
        h.getByField('House_Name', self.data[0].get('House_Name'))
        if len(h.data) > 0 and h.data[0][h.pk] != self.data[0][self.pk]:
            self.errors.append(f"House name already exists.")
        
        if len(self.errors) == 0:
            return True
        else:
            return False
