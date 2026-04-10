import pymssql

atm_id = 6424

def alert_par(atm_id):
    try:
        conn = pymssql.connect(
            server='192.168.1.211',
            port=1433,
            user='CMMS',
            password="Rax@123",
            database="CMMS"
        )
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM AtmAlert Where Atmid={atm_id}")
        rows = cursor.fetchall()

        for row in rows:
            atmid = row[1]
            atmloc = row[3]
            alerttime = row[5]
            alertname = row[4]
            receivedtime = row[28]

            return atmid, atmloc, alerttime, alertname, receivedtime

        cursor.close()
        conn.close()

    except Exception as e:
        print(e)