import streamlit as st
import pymongo
from datetime import date
myclient = pymongo.MongoClient("mongodb+srv://shivam:Shivam#123@cluster0.phjbab5.mongodb.net/?appName=Cluster0")
mydb = myclient["mydatabase"]
my=mydb["user_info"]




st.header("Register")
st.caption(":red[*] All fields are required")
name=st.text_input("UserName :red[*]")
password=st.text_input("Password :red[*]", type="password")
con_password=st.text_input("Confirm Password :red[*]", type="password")
g=st.radio("Gender :red[*]",['M','F'], index=None)
email=st.text_input("Email :red[*]")
dob=st.date_input(
    "DOB :red[*]",
    min_value=date(1950, 1, 1),
    max_value=date.today()
)
b1=st.button("SAVE")


       
 
if b1:
       
       if password != con_password:
              st.error("Passwords do not match")
       
       elif my.find_one({"name": name}):
              st.error("Username already exists")

       else:
              my.insert_one({"name":name,"password":password, "gender":g,"Email":email,"dob":str(dob)})
              st.success("Your data are saved!!")
              
              str=my.find({"name":name})
              for data in str:
                     st.session_state["name"]=data['name']
                     st.switch_page("pages/profile.py")


              
             



