from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from time import sleep
import re
import csv
rowText = []

#==Function defs==
def initDriver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    driver = webdriver.Chrome(options=options)
    driver.get("https://apps.telapoint.com/TelaPointHome/Account/LogOn")
    return driver

def readInvTable():
    locTable = driver.find_element(By.XPATH, "//*[@id='detailsListTableDiv']/table/tbody")
    rowList = locTable.find_elements(By.XPATH,'//*[@id="detailsListTableDiv"]/table/tbody/tr')
    for e in rowList:
        rowText.append(e.text)

def extractTank(string):
    temp = re.split(' - |/| ~ | [|]', string)
    return temp[0:2]

def formatRow(raw):
    rawLen = len(raw)
    counter = int(rawLen / 2)
    fRow = []
    for x in range(counter):
        name = []
        nameX = x * 2
        tankX = nameX + 1
        nameRaw = raw[nameX].rsplit('\n')
        tankRaw = raw[tankX].rsplit('\n')
        tankCount = int((len(tankRaw) - 1) / 9)
        for y in range(tankCount):
            z = y * 9 + 4
            zz = z + 1
            fRow.append(nameRaw[3])
            fRow.extend(extractTank(tankRaw[z]))
            fRow.append(tankRaw[zz])
    return fRow

def formatCSV(fList, col):
    rCount = int(len(fList) / col)
    fCSV = []
    for x in range(rCount):
        xx = x * col
        y = xx + col
        fCSV.append(fList[xx:y])
    return fCSV

#==class def==
class is_vis(object): #not working
    def __init__(self, locator):
        self.locator = locator

    def __call__(self, driver):
        element = driver.find_element(*self.locator)
        try:
            if 'true' in element.get_attribute('hidden'):
                return False
        except:
            return True
        
#==Script start==
driver = initDriver()
wait = WebDriverWait(driver, timeout=2)

print("Logging in")
elemUser = driver.find_element(By.NAME, "UserName")
elemPass = driver.find_element(By.NAME, "Password")
elemUser.clear()
elemUser.send_keys(LOGIN HERE)
elemPass.clear()
elemPass.send_keys(PASSWORD HERE)
driver.find_element(By.ID, "btnLogin").click()

print("Loading SmartReplenish")
driver.find_element(By.ID, "idSmartReplenishButton").click()
driver.find_element(By.XPATH, '//*[@id="sites-list-column-84"]').click()
driver.find_element(By.XPATH, '//*[@id="dropdownFilterBox"]/div[1]').click()
wait.until(EC.text_to_be_present_in_element((By.XPATH, '//*[@id="detailsListTableDiv"]/table/tfoot/tr/td/tp-pager/div/div'), 'Page'))
pageInd = driver.find_element(By.XPATH, '//*[@id="detailsListTableDiv"]/table/tfoot/tr/td/tp-pager/div/div')
pageCount = int(pageInd.text[8])
sleep(3)


for x in range(pageCount):
    count = x + 1
    print("Entering read page cycle ", count, " of ", pageCount)
    driver.find_element(By.XPATH, "//*[@id='gridOptions']/div/span[1]/button[2]").click()
    driver.find_element(By.XPATH, "//*[@id='gridOptions']/div/span[1]/button[2]").click()
    #wait.until(is_vis((By.XPATH, '//*[@id="detailsListTableDiv"]/table/tbody/tr[2]')))
    wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="detailsListTableDiv"]/table/tbody/tr[2]/td/table/tbody[1]/tr[1]/td[3]')))
    readInvTable()
    if count != 3:
        driver.find_element(By.XPATH, '//*[@id="detailsListTableDiv"]/table/tfoot/tr/td/tp-pager/div/nav/ul/li[6]/a').click()

tankFormated = formatRow(rowText)
rows = formatCSV(tankFormated, 4)
rNames = ['Site', 'Product', 'Gallons', 'Last reading']
with open('readings.csv', 'w', newline='') as f:
     
    # using csv.writer method from CSV package
    write = csv.writer(f, dialect='excel')
     
    write.writerow(rNames)
    write.writerows(rows)
