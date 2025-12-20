from baseObject import baseObject

class house_outputs(baseObject):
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
    
    def _getPulletRemaining(self, house_id, date):
        """Get pullet remaining count for a house up to a date"""
        sql = '''SELECT 
                    COALESCE(MAX(Pullet_Placed), 0) as placed,
                    COALESCE(SUM(Pullet_Mort), 0) + COALESCE(SUM(Pullet_Cull), 0) + COALESCE(SUM(Pullet_SexingError), 0) as losses
                 FROM maxweb_house_inputs 
                 WHERE House_ID = %s AND Date <= %s'''
        self.cur.execute(sql, [house_id, date])
        row = self.cur.fetchone()
        if row:
            return (row['placed'] or 0) - (row['losses'] or 0)
        return 0
    
    def _addCalculated(self, rows):
        """Add calculated fields: Total_Eggs, Hen_Housed_Pct, Egg_Mass_g, cumulative metrics"""
        if not rows:
            return rows
        
        # Track cumulative values per house
        house_cum = {}
        
        for row in rows:
            hid = row['House_ID']
            if hid not in house_cum:
                house_cum[hid] = {'total_eggs': 0, 'he_total': 0, 'days': 0}
            
            # Calculate Total_Eggs (sum of all egg categories)
            total = 0
            egg_fields = ['Hatching_Eggs', 'B_Grade', 'Mis_Shaped', 'Large_Eggs', 'Floor_Eggs', 
                         'Small_Eggs', 'Chipped_Eggs', 'Cracked_Eggs', 'Bin_Eggs', 'Plastic_Dirty', 'Soft_Shelled']
            for f in egg_fields:
                total += row.get(f) or 0
            row['Total_Eggs'] = total
            
            # Get pullet remaining for Hen_Housed_Pct calculation
            remaining = self._getPulletRemaining(hid, row['Date'])
            
            # Hen_Housed_Pct = Total_Eggs / Pullet_Remaining * 100
            if remaining and remaining > 0:
                row['Hen_Housed_Pct'] = round(total / remaining * 100, 2)
            else:
                row['Hen_Housed_Pct'] = None
            
            # Egg_Mass_g = Egg_Weight_g * Hen_Housed_Pct / 100
            if row.get('Egg_Weight_g') and row.get('Hen_Housed_Pct'):
                row['Egg_Mass_g'] = round(float(row['Egg_Weight_g']) * float(row['Hen_Housed_Pct']) / 100, 2)
            else:
                row['Egg_Mass_g'] = None
            
            # Cumulative calculations
            house_cum[hid]['total_eggs'] += total
            house_cum[hid]['he_total'] += row.get('Hatching_Eggs') or 0
            house_cum[hid]['days'] += 1
            
            # Eggs/Bird Cumulative
            if remaining and remaining > 0:
                row['Eggs_Bird_Cum'] = round(house_cum[hid]['total_eggs'] / remaining, 2)
                row['HE_Bird_Cum'] = round(house_cum[hid]['he_total'] / remaining, 2)
            else:
                row['Eggs_Bird_Cum'] = None
                row['HE_Bird_Cum'] = None
            
            # HE Utilization = HE / Total * 100
            if total > 0:
                row['HE_Util_Cum'] = round(house_cum[hid]['he_total'] / house_cum[hid]['total_eggs'] * 100, 2)
            else:
                row['HE_Util_Cum'] = None
        
        return rows
    
    def getAll(self, house_ids=None, order='Date ASC'):
        self.data = []
        if house_ids:
            placeholders = ','.join(['%s'] * len(house_ids))
            sql = f'''SELECT o.*, h.House_Name FROM `{self.tn}` o
                      LEFT JOIN `maxweb_houses` h ON o.House_ID = h.House_ID
                      WHERE o.House_ID IN ({placeholders}) ORDER BY {order};'''
            self.cur.execute(sql, house_ids)
        else:
            sql = f'''SELECT o.*, h.House_Name FROM `{self.tn}` o
                      LEFT JOIN `maxweb_houses` h ON o.House_ID = h.House_ID
                      ORDER BY {order};'''
            self.cur.execute(sql)
        for row in self.cur:
            self.data.append(row)
        self.data = self._addCalculated(self.data)
    
    def getByHouse(self, house_id, order='Date ASC'):
        self.data = []
        sql = f'''SELECT o.*, h.House_Name FROM `{self.tn}` o
                  LEFT JOIN `maxweb_houses` h ON o.House_ID = h.House_ID
                  WHERE o.House_ID = %s ORDER BY {order};'''
        self.cur.execute(sql, [house_id])
        for row in self.cur:
            self.data.append(row)
        self.data = self._addCalculated(self.data)
    
    def getById(self, id):
        self.data = []
        sql = f'''SELECT o.*, h.House_Name FROM `{self.tn}` o
                  LEFT JOIN `maxweb_houses` h ON o.House_ID = h.House_ID
                  WHERE o.`{self.pk}` = %s;'''
        self.cur.execute(sql, [id])
        for row in self.cur:
            self.data.append(row)
        self.data = self._addCalculated(self.data)
