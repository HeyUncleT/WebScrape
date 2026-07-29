import mechanicalsoup
import datetime
import urllib.parse
import json
import csv


# inititialize browser
browser = mechanicalsoup.StatefulBrowser()

# open login page
browser.open("https://apps.telapoint.com/TelaPointHome/Account/LogOn")
form = browser.select_form()
form.set("UserName", "(USERNAME HERE)")
form.set("Password", "(PASSWORD HERE)")
browser.submit_selected()

# interact with API
browser.open("https://apps.telapoint.com/SmartReplenish")
response = browser.get(f"{browser.url}/Api/ListOptions/SiteGroup?srListType=8")
company_json = response.json()

# prep date for allSite call
date = datetime.datetime.today()
dateDelta = datetime.timedelta(days=1)
date2 = date - dateDelta
startDate = urllib.parse.quote(date2.strftime('%m/%d/%Y %H:%M'))
endDate = urllib.parse.quote(date.strftime('%m/%d/%Y %H:%M'))

# initiate call
site_list = browser.get(f"{browser.url}/api/ExceptionsManagement/List/allSites?startRow=1&rowCount=10000&hours=24&threshold=1&summedBy=Grade&search=&startDate={startDate}&endDate={endDate}&startDateUTC=&endDateUTC=")
site_json = site_list.json()

# write json data
#with open('scrape.json', 'w', encoding='utf-8') as f:
#    json.dump(response_json, f, ensure_ascii=False, indent=4)

# prep id_list for tank details API    
id_count = site_json['totalCount']
id_list = {'siteIds': [], 'threshold':1, 'hours':"24"}
for x in range(id_count):
    y = x - 1
    id_list['siteIds'].append(site_json['rows'][y]['id'])
    
# call tank details API
tank_list = browser.post(f"{browser.url}/api/ExceptionsManagement/List/allSites/TankDetail", data=id_list)
tank_json = tank_list.json()

# combine the two data blocks
holder = []
for item1 in site_json['rows']:
    for item2 in tank_json:
        if item1['id'] == item2['id']:
            holder.append({**item1, **item2})

# create a list with the data we want            
inv_list = []
inv_count = len(holder)
for x in range(inv_count):
    y = x - 1
    tank_data = []
    tank_count = len(holder[y]['data'])
    for xx in range(tank_count):
        yy = xx - 1

        # Sort key used for hieuretical sorting
        grade = holder[y]['data'][yy]['grade']
        if grade.lower() == "unl":
            sort = 1
        elif  grade.lower() == "pre":
            sort = 3
        elif grade.lower() == "pre non-oxy":
            sort = 4
        elif grade.lower() == "diesel":
            sort = 5
        elif grade.lower() == "mid":
            sort = 2
        elif grade.lower() == "red diesel":
            sort = 6
        else:
            sort = 0
        
        tank_grade = f"{holder[y]['data'][yy]['tankNumber']} - {grade}"
        tank_vol = holder[y]['data'][yy]['currentInventory']
        tank_cap = holder[y]['data'][yy]['currentCapacity']
        tank_lastR = holder[y]['data'][yy]['lastReadingDateTime']
        tank_data.append({"Grade": tank_grade, "Volume": tank_vol, "Capacity": tank_cap, "SortKey": sort, "LastReading": tank_lastR})
    inv_list.append({"id": holder[y]['id'],
                    "Name": holder[y]['columns'][4]['value'], 
                    "Address": holder[y]['columns'][6]['value'],
                    "City": holder[y]['columns'][5]['value'],
                    "Lat": holder[y]['locationLat'],
                    "Long": holder[y]['locationLong'],
                    "Tanks": tank_data})

rNames = ['id', 'Site', 'Address', 'City', 'Latitude', 'Longitude', 'Product', 'Gallons', 'Capacity', "Sort key", 'Last reading']
with open('readings.csv', 'w', newline='') as f: 

    # using csv.writer method from CSV package
    write = csv.writer(f, dialect='excel')
    write.writerow(rNames)
    for x in range(len(inv_list)):
        y = x - 1
        mid = []
        for xx in range(len(inv_list[y]['Tanks'])):
            yy = xx - 1 
            row = [inv_list[y]['id'],
                   inv_list[y]['Name'], 
                   inv_list[y]['Address'],
                   inv_list[y]['City'],
                   inv_list[y]['Lat'],
                   inv_list[y]['Long'],
                   inv_list[y]['Tanks'][yy]['Grade'],
                   inv_list[y]['Tanks'][yy]['Volume'],
                   inv_list[y]['Tanks'][yy]['Capacity'],
                   inv_list[y]['Tanks'][yy]['SortKey'],
                   inv_list[y]['Tanks'][yy]['LastReading']]
            write.writerow(row)
            

    
    
