df = (
    spark.read
        .format("csv")
        .option("header", "true")
        .load("/Volumes/customer_cat/default/get_started_upload_demo/customers.csv")
)

display(df)
