from baseObject import baseObject

class ross308_standards(baseObject):
    def __init__(self):
        self.setup()
    
    def verify_new(self):
        self.errors = []
        if len(self.errors) == 0:
            return True
        return False
    
    def verify_update(self):
        return self.verify_new()
    
    def getByAge(self, age_weeks):
        self.data = []
        sql = f'''SELECT * FROM `{self.tn}` WHERE `Age_Weeks` = %s;'''
        self.cur.execute(sql, [age_weeks])
        for row in self.cur:
            self.data.append(row)
