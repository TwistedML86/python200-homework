# Project 08

## Part A: Supabase Setup

I created my Supabase project named python200 and saved my project URL and anon key in my local .env file. I confirmed that Git ignores the .env file. I ran the provided SQL and checked that weather_raw and weather_enriched were created in the Table Editor. Both tables were empty when I first created them. They now contain data from the later assignments.

## Part B: AWS Cost Comparison

For Scenario A, I selected one Linux t3.micro instance with On-Demand pricing for 160 hours per month. The estimated cost was $1.66 per month.

For Scenario B, I selected one Linux p3.2xlarge GPU instance for 730 hours per month ($2,233.80), an RDS db.m5.large database ($141.44), and 1 TB of S3 Standard storage ($23.55). The total was $2,398.79 per month. Both scenarios used US East (N. Virginia).

For the database estimate, I assumed PostgreSQL, Single-AZ deployment, 100% utilization, and 100 GB of General Purpose SSD (gp2) storage. I excluded RDS Proxy, Database Insights, and Extended Support. The S3 estimate excluded requests and data transfer.

The price difference surprised me. At first, I thought storage caused most of the expense, but the GPU instance was the biggest cost. Scenario A would be more affordable for basic Python programs and small projects. Scenario B could be worth the extra cost for demanding machine learning work that benefits from a GPU. I would only run the GPU when needed instead of leaving it running all month.

These were calculator estimates. I did not purchase or deploy any AWS resources.


### AWS Pricing Calculator Estimate
https://calculator.aws/#/estimate?id=45c093ba693a2ead7b68694acf47958e376508a5


## Part C: Video Demonstration

[Week 8 Project Demonstration](https://youtu.be/g_U_RBCIBmk)