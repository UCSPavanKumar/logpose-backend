import requests

towers = ['SF','SE','SG','SH']
floors = range(17)
houses = range(11)

for i in towers:
    for f in floors:
        for h in houses:
            data = {
                "tower":i,
                "floor":f,
                "house_no":h,
                "contact_no":"9999999999",
                "name":"xxxxxx"
            }
            r = requests.post('http://localhost:8000/api/v1/address/addAddress',json=data,headers={"Accept":"application/json"})
            print(r.json())