import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy import text

df=pd.read_csv("sales_rae.csv")

# print(df.head())

df['customer_name']= df['customer_name'].str.title()
df['product']= df['product'].str.title()

df['total_price']=df['quantity']*df['price_per_unit']

df['order_date']=pd.to_datetime(df['order_date'])

# Find the week day
df['weekday']=df['order_date'].dt.day_name()

# connect to mysql

user = 'root' # <- update to your user (same as mysql workbench)
password = 'Kowsi#13' # <- update to your password (same as mysql workbench)
db = 'etl_practice' # <- update the db name 
host = 'localhost' # localhost or 127.0.0.1
port = '3306' # <- default port

engine=create_engine(f"mysql+pymysql://{user}:{password}@{host}/")

with engine.connect() as conn:
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {db}; "))
    conn.commit()

engine=create_engine(f"mysql+pymysql://{user}:{password}@{host}/{db}")

#we are going to define our database
with engine.connect() as conn:
    conn.execute(text("""
          CREATE TABLE IF NOT EXISTS sales(
                      order_id INT PRIMARY KEY,
                      customer_name VARCHAR(50),
                      product VARCHAR(100),
                      quantity INT,
                      price_per_unit FLOAT,
                      order_date DATE,
                      total_price FLOAT,
                      weekday VARCHAR(20))
       

"""))

#LOAD
try:

    df.to_sql("sales",con=engine,if_exists="append",index=False)
except:
    print("Duplicate rows Skipped")

print("Data Loaded successfully")

with engine.connect() as conn:
    conn.execute(text("""
          UPDATE sales
          SET total_price= quantity * price_per_unit,
                 weekday= DAYNAME(order_date)
        WHERE total_price IS NULL OR weekday is NULL;
                      
        

"""))
    
    conn.commit()
    print("columns updated")

summary_df=pd.read_sql(""" SELECT product,SUM(total_price) as total_revenue from sales group by product
                       order by total_revenue desc;""",con=engine)


full_df=pd.read_sql("SELECT * from sales",con=engine)


with pd.ExcelWriter("sales_report.xlsx", engine="openpyxl") as writer:
    full_df.to_excel(writer, sheet_name="Full Data", index=False)
    summary_df.to_excel(writer, sheet_name="Summary", index=False)

print("Data loaded to excel successfully")
