from baseObject import baseObject

class hatchery(baseObject):
    def __init__(self):
        self.setup()
    
    def verify_new(self):
        self.errors = []
        
        if not self.data[0].get('Date'):
            self.errors.append('Date is required.')
        
        return len(self.errors) == 0
    
    def verify_update(self):
        return self.verify_new()
    
    def _addCalculated(self, rows):
        """Add calculated fields: Total_Production, Hatch_Pct, Fertility_Pct"""
        if not rows:
            return rows
        
        egg_fields = ['Hatching_Eggs', 'Large_Eggs', 'Small_Eggs', 'Mis_Shaped', 
                      'Floor_Eggs', 'Plastic_Dirty', 'Chipped_Eggs', 'Cracked_Eggs', 'Bin_Eggs']
        
        for row in rows:
            # Calculate Total_Production
            total = 0
            for f in egg_fields:
                total += int(row.get(f) or 0)
            row['Total_Production'] = total
            
            eggs_set = int(row.get('Eggs_Set') or 0)
            eggs_fertile = int(row.get('Eggs_Fertile') or 0)
            chicks = int(row.get('Chicks_Produced') or 0)
            
            # Fertility % = Eggs Fertile / Eggs Set * 100
            if eggs_set > 0:
                row['Fertility_Pct'] = round(eggs_fertile / eggs_set * 100, 2)
            else:
                row['Fertility_Pct'] = None
            
            # Hatch % = Chicks / Eggs Set * 100
            if eggs_set > 0:
                row['Hatch_Pct'] = round(chicks / eggs_set * 100, 2)
            else:
                row['Hatch_Pct'] = None
            
            # Hatch of Fertile % = Chicks / Eggs Fertile * 100
            if eggs_fertile > 0:
                row['Hatch_Fertile_Pct'] = round(chicks / eggs_fertile * 100, 2)
            else:
                row['Hatch_Fertile_Pct'] = None
        
        return rows
    
    def getAll(self, order='Date DESC'):
        self.data = []
        sql = f'''SELECT ht.*, h.House_Name FROM `{self.tn}` ht
                  LEFT JOIN `maxweb_houses` h ON ht.House_ID = h.House_ID
                  ORDER BY {order};'''
        self.cur.execute(sql)
        for row in self.cur:
            self.data.append(row)
        self.data = self._addCalculated(self.data)
    
    def getById(self, id):
        self.data = []
        sql = f'''SELECT ht.*, h.House_Name FROM `{self.tn}` ht
                  LEFT JOIN `maxweb_houses` h ON ht.House_ID = h.House_ID
                  WHERE ht.`{self.pk}` = %s;'''
        self.cur.execute(sql, [id])
        for row in self.cur:
            self.data.append(row)
        self.data = self._addCalculated(self.data)
