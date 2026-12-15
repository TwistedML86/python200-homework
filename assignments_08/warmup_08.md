# Week 8 Warmup

## Part 1: Cloud Concepts

### Question 1

Cloud computing lets me rent computing resources and pay for what
I use. Owning servers means buying the equipment and handling its
maintenance, even when I am not using it.

### Question 2

Vertical scaling means making one machine more powerful, such as
adding more RAM or a faster GPU. Horizontal scaling means adding
more machines to share the work.

- Viral web app: Horizontal scaling can spread the extra users
  across more machines.
- Slow model training: Vertical scaling provides a stronger GPU
  and more RAM on one machine.
- Processing 10,000 files: Horizontal scaling lets several
  machines process different files at the same time.

### Question 3

- Gmail is SaaS because I use the email service without managing
  its servers or software.
- Azure Virtual Machines is IaaS because I rent a machine and
  manage its operating system and software.
- AWS S3 is IaaS because it provides storage while I manage my
  files and who can access them.
- GitHub Codespaces is PaaS because it gives me a development
  environment without setting up the server myself.
- Snowflake is SaaS because I use its data platform while the
  company manages the service.
- Supabase is BaaS because it provides backend features like
  a database, authentication, and APIs.

IaaS provides basic resources like virtual machines and storage.
With Azure Virtual Machines, I manage the operating system,
installed programs, and my data.

PaaS provides an environment for developing or running software.
With GitHub Codespaces, I manage my code and project dependencies,
while GitHub manages the infrastructure.

SaaS is software that is ready to use. With Gmail, I manage my
account, settings, and messages, while Google maintains the software.

### Question 4

A managed data platform like Snowflake or Databricks brings tools
for storing and working with data together. Using AWS or GCP
directly means I have to choose and connect more of those services
myself.

I gain convenience and spend less time managing the setup.
I give up some control, and moving to another platform may be harder.

### Question 5

The cloud may not be the best choice when the data is small enough to process on my own computer and does not require much computing power. For example, when testing a small Python project, running it locally may be faster and cheaper than using cloud services.


## Part 2: Cloud Landscape

### Question 1

- AWS has a wide range of services. It can work for large companies,
  startups, and nonprofits with technical teams.
- GCP is strong in data analysis and machine learning. Organizations
  working with large datasets or ML projects may choose it.
- Azure connects closely with Microsoft products. It is useful for
  companies and government organizations already using those tools.

### Question 2

1. Supabase is easier for students to access because we can create
   our own accounts without waiting for an organization invitation.
2. It uses a relational database, so we practice SQL and working
   with rows and columns instead of only storing files.
3. The raw and enriched tables make our pipeline easier to follow
   and check at each step.

This tells me to choose a tool based on my project, budget, and
how easy it is to get started. The biggest provider is not always
the best choice for what I need.

### Question 3

- For 10 TB of images, I would use object storage such as AWS S3.
- For four hours of GPU training, I would use compute such as
  an AWS EC2 GPU instance and shut it down afterward.
- For a web API that adjusts to traffic, I would use serverless
  compute such as Google Cloud Run.
- For sending data to an LLM and getting text back, I would use
  an LLM API such as Azure OpenAI.

### Question 4

I could make a weather project that helps me decide which days
might be good for running. I would store the weather records in
Supabase and use Azure OpenAI to write short explanations.

Using one provider could make account management and billing
simpler. However, I would give up some freedom to choose the
services that fit each part of my project.

