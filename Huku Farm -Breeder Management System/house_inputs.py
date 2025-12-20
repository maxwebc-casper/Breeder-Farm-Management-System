from baseObject import baseObject

class house_inputs(baseObject):
    def __init__(self):
        self.setup()
    
    def verify_new(self):
        self.errors = []
        
        if not self.data[0].get('House_ID'):
            self.errors.append('House is required.')
        
        if not self.data[0].get('Date'):
            self.errors.append('Date is required.')
        
        if len(self.errors) == 0:
            return True
        else:
            return False
    
    def verify_update(self):
        return self.verify_new()
    
    def _addCalculated(self, rows):
        """Add calculated fields: Pullet_Remaining, Cockrel_Remaining"""
        if not rows:
            return rows
        
       
        house_data = {}
        for row in rows:
            hid = row['House_ID']
            if hid not in house_data:
                house_data[hid] = {'pullet_placed': 0, 'pullet_loss': 0, 'cockrel_placed': 0, 'cockrel_loss': 0}
            
            if row.get('Pullet_Placed'):
                house_data[hid]['pullet_placed'] = row['Pullet_Placed']
            if row.get('Cockrel_Placed'):
                house_data[hid]['cockrel_placed'] = row['Cockrel_Placed']
            
            house_data[hid]['pullet_loss'] += (row.get('Pullet_Mort') or 0) + (row.get('Pullet_Cull') or 0) + (row.get('Pullet_SexingError') or 0)
            house_data[hid]['cockrel_loss'] += (row.get('Cockrel_Mort') or 0) + (row.get('Cockrel_Cull') or 0) + (row.get('Cockrel_SexingError') or 0)
            
            row['Pullet_Remaining'] = house_data[hid]['pullet_placed'] - house_data[hid]['pullet_loss']
            row['Cockrel_Remaining'] = house_data[hid]['cockrel_placed'] - house_data[hid]['cockrel_loss']
        
        return rows
    
    def getAll(self, house_ids=None, order='Date DESC'):
        self.data = []
        if house_ids:
            placeholders = ','.join(['%s'] * len(house_ids))
            sql = f'''SELECT i.*, h.House_Name FROM `{self.tn}` i
                      LEFT JOIN `maxweb_houses` h ON i.House_ID = h.House_ID
                      WHERE i.House_ID IN ({placeholders}) ORDER BY {order};'''
            self.cur.execute(sql, house_ids)
        else:
            sql = f'''SELECT i.*, h.House_Name FROM `{self.tn}` i
                      LEFT JOIN `maxweb_houses` h ON i.House_ID = h.House_ID
                      ORDER BY {order};'''
            self.cur.execute(sql)
        for row in self.cur:
            self.data.append(row)
        self.data = self._addCalculated(self.data)
    
    def getByHouse(self, house_id, order='Date DESC'):
        self.data = []
        sql = f'''SELECT i.*, h.House_Name FROM `{self.tn}` i
                  LEFT JOIN `maxweb_houses` h ON i.House_ID = h.House_ID
                  WHERE i.House_ID = %s ORDER BY {order};'''
        self.cur.execute(sql, [house_id])
        for row in self.cur:
            self.data.append(row)
        self.data = self._addCalculated(self.data)
    
    def getById(self, id):
        self.data = []
        sql = f'''SELECT i.*, h.House_Name FROM `{self.tn}` i
                  LEFT JOIN `maxweb_houses` h ON i.House_ID = h.House_ID
                  WHERE i.`{self.pk}` = %s;'''
        self.cur.execute(sql, [id])
        for row in self.cur:
            self.data.append(row)
        self.data = self._addCalculated(self.data)
    
    def getPulletPlaced(self, house_id):
        """Get the Pullet_Placed value for a house"""
        sql = f'''SELECT Pullet_Placed FROM `{self.tn}` 
                  WHERE House_ID = %s AND Pullet_Placed IS NOT NULL 
                  ORDER BY Date ASC LIMIT 1;'''
        self.cur.execute(sql, [house_id])
        row = self.cur.fetchone()
        return row['Pullet_Placed'] if row else 0
