FEW_SHOT_EXAMPLES = [
    # --- Simple Selections & Counts ---
    {
        "question": "How many employees are there in the company?",
        "sql": "SELECT COUNT(*) FROM employees;"
    },
    {
        "question": "List all the music genres.",
        "sql": "SELECT Name FROM genres;"
    },
    {
        "question": "Show me all the customers from Brazil.",
        "sql": "SELECT FirstName, LastName, City, Country FROM customers WHERE Country = 'Brazil';"
    },
    {
        "question": "What are the different media types available?",
        "sql": "SELECT Name FROM media_types;"
    },
    {
        "question": "Who is the general manager?",
        "sql": "SELECT FirstName, LastName, Title FROM employees WHERE Title = 'General Manager';"
    },

    # --- Aggregations & Grouping ---
    {
        "question": "What is the total revenue for the year 2010?",
        "sql": "SELECT SUM(Total) FROM invoices WHERE strftime('%Y', InvoiceDate) = '2010';"
    },
    {
        "question": "Count the number of tracks for each genre.",
        "sql": "SELECT g.Name, COUNT(t.TrackId) AS NumberOfTracks FROM genres g JOIN tracks t ON g.GenreId = t.GenreId GROUP BY g.Name ORDER BY NumberOfTracks DESC;"
    },
    {
        "question": "Which city has the most customers?",
        "sql": "SELECT City, COUNT(CustomerId) AS CustomerCount FROM customers GROUP BY City ORDER BY CustomerCount DESC LIMIT 1;"
    },
    {
        "question": "Calculate the total sales for each country.",
        "sql": "SELECT BillingCountry, SUM(Total) AS TotalSales FROM invoices GROUP BY BillingCountry ORDER BY TotalSales DESC;"
    },
    {
        "question": "Show the number of albums for each artist.",
        "sql": "SELECT ar.Name, COUNT(al.AlbumId) as AlbumCount FROM artists ar JOIN albums al ON ar.ArtistId = al.ArtistId GROUP BY ar.Name ORDER BY AlbumCount DESC;"
    },

    # --- Joins & Intermediate Queries ---
    {
        "question": "Find all tracks in the 'Rock' genre.",
        "sql": "SELECT t.Name FROM tracks t JOIN genres g ON t.GenreId = g.GenreId WHERE g.Name = 'Rock';"
    },
    {
        "question": "List all tracks for the album 'Let There Be Rock'.",
        "sql": "SELECT t.Name, al.Title FROM tracks t JOIN albums al ON t.AlbumId = al.AlbumId WHERE al.Title = 'Let There Be Rock';"
    },
    {
        "question": "Who are the customers supported by Jane Peacock?",
        "sql": "SELECT c.FirstName, c.LastName FROM customers c JOIN employees e ON c.SupportRepId = e.EmployeeId WHERE e.FirstName = 'Jane' AND e.LastName = 'Peacock';"
    },
    {
        "question": "Which artist made the album 'IV'?",
        "sql": "SELECT ar.Name FROM artists ar JOIN albums al ON ar.ArtistId = al.ArtistId WHERE al.Title = 'IV';"
    },
    {
        "question": "Show the top 10 longest tracks.",
        "sql": "SELECT Name, Milliseconds FROM tracks ORDER BY Milliseconds DESC LIMIT 10;"
    },

    # --- Complex & Multi-Join Queries ---
    {
        "question": "Who is the top-spending customer?",
        "sql": "SELECT c.FirstName, c.LastName, SUM(i.Total) AS TotalSpent FROM customers c JOIN invoices i ON c.CustomerId = i.CustomerId GROUP BY c.CustomerId ORDER BY TotalSpent DESC LIMIT 1;"
    },
    {
        "question": "Find the top 5 selling artists.",
        "sql": """SELECT ar.Name, SUM(ii.UnitPrice * ii.Quantity) AS TotalSales
                 FROM artists ar
                 JOIN albums al ON ar.ArtistId = al.ArtistId
                 JOIN tracks t ON al.AlbumId = t.AlbumId
                 JOIN invoice_items ii ON t.TrackId = ii.TrackId
                 GROUP BY ar.Name
                 ORDER BY TotalSales DESC
                 LIMIT 5;"""
    },
    {
        "question": "What is the most popular genre for customers in the USA?",
        "sql": """SELECT g.Name, COUNT(ii.InvoiceLineId) AS PurchaseCount
                 FROM genres g
                 JOIN tracks t ON g.GenreId = t.GenreId
                 JOIN invoice_items ii ON t.TrackId = ii.TrackId
                 JOIN invoices i ON ii.InvoiceId = i.InvoiceId
                 WHERE i.BillingCountry = 'USA'
                 GROUP BY g.Name
                 ORDER BY PurchaseCount DESC
                 LIMIT 1;"""
    },
    {
        "question": "List all tracks that have never been purchased.",
        "sql": "SELECT t.Name FROM tracks t LEFT JOIN invoice_items ii ON t.TrackId = ii.TrackId WHERE ii.InvoiceLineId IS NULL;"
    },
    {
        "question": "Show the total sales made by each sales support agent.",
        "sql": """SELECT e.FirstName || ' ' || e.LastName AS EmployeeName, SUM(i.Total) AS TotalSales
                 FROM employees e
                 JOIN customers c ON e.EmployeeId = c.SupportRepId
                 JOIN invoices i ON c.CustomerId = i.CustomerId
                 WHERE e.Title = 'Sales Support Agent'
                 GROUP BY EmployeeName
                 ORDER BY TotalSales DESC;"""
    },
    {
        "question": "Find the artist with the most tracks in the database.",
        "sql": """SELECT ar.Name, COUNT(t.TrackId) AS TrackCount
                 FROM artists ar
                 JOIN albums al ON ar.ArtistId = al.ArtistId
                 JOIN tracks t ON al.AlbumId = t.AlbumId
                 GROUP BY ar.Name
                 ORDER BY TrackCount DESC
                 LIMIT 1;"""
    },
    {
        "question": "Which customers have purchased tracks from the 'Classical' genre?",
        "sql": """SELECT DISTINCT c.FirstName, c.LastName
                 FROM customers c
                 JOIN invoices i ON c.CustomerId = i.CustomerId
                 JOIN invoice_items ii ON i.InvoiceId = ii.InvoiceId
                 JOIN tracks t ON ii.TrackId = t.TrackId
                 JOIN genres g ON t.GenreId = g.GenreId
                 WHERE g.Name = 'Classical';"""
    },
    {
        "question": "Show the manager for each employee.",
        "sql": "SELECT e1.FirstName || ' ' || e1.LastName AS Employee, e2.FirstName || ' ' || e2.LastName AS Manager FROM employees e1 LEFT JOIN employees e2 ON e1.ReportsTo = e2.EmployeeId;"
    },
    {
        "question": "Find the average number of tracks per playlist.",
        "sql": "SELECT AVG(TrackCount) AS AverageTracksPerPlaylist FROM (SELECT COUNT(TrackId) AS TrackCount FROM playlist_track GROUP BY PlaylistId);"
    },
    {
        "question": "List the top 3 countries by total invoice amount.",
        "sql": "SELECT BillingCountry, SUM(Total) as TotalAmount FROM invoices GROUP BY BillingCountry ORDER BY TotalAmount DESC LIMIT 3;"
    },
    {
        "question": "Which invoice has the most line items?",
        "sql": "SELECT InvoiceId, COUNT(InvoiceLineId) AS LineItemCount FROM invoice_items GROUP BY InvoiceId ORDER BY LineItemCount DESC LIMIT 1;"
    },
    {
        "question": "Find all tracks that are longer than the average track length.",
        "sql": "SELECT Name, Milliseconds FROM tracks WHERE Milliseconds > (SELECT AVG(Milliseconds) FROM tracks);"
    },
    {
        "question": "Show the total number of tracks for each playlist.",
        "sql": "SELECT p.Name, COUNT(pt.TrackId) AS NumberOfTracks FROM playlists p JOIN playlist_track pt ON p.PlaylistId = pt.PlaylistId GROUP BY p.Name ORDER BY NumberOfTracks DESC;"
    },
    {
        "question": "What is the total sales amount for each month in 2012?",
        "sql": "SELECT strftime('%Y-%m', InvoiceDate) AS InvoiceMonth, SUM(Total) AS MonthlySales FROM invoices WHERE strftime('%Y', InvoiceDate) = '2012' GROUP BY InvoiceMonth ORDER BY InvoiceMonth;"
    },
    {
        "question": "Find the percentage of total revenue that comes from the top 5 customers.",
        "sql": """WITH CustomerTotal AS (
                    SELECT CustomerId, SUM(Total) AS TotalSpent
                    FROM invoices
                    GROUP BY CustomerId
                    ORDER BY TotalSpent DESC
                    LIMIT 5
                 )
                 SELECT (SUM(ct.TotalSpent) * 100.0) / (SELECT SUM(Total) FROM invoices) AS PercentageOfTotalRevenue
                 FROM CustomerTotal ct;"""
    }
]

USER_PROMPT ="""
       ### Database Schema
       Use the following schema to construct the query:
       {schema}
       ### Few-Shot Examples
       Follow the pattern of these examples to generate the query.
       {top_examples}
       ### Task
       Generate the SQL query for the following question:
       Q: {user_question}
       A:
    """

USER_PROMPT_TEMPLATE_DEBUG = """
### Database Schema
Use the following schema to construct the query:
{schema}

### Original User Question
The goal was to answer this question:
Q: {user_question}

### Incorrect SQL Query
The following query was generated but it has a syntax error:
```sql
{incorrect_sql}

### Error in the generate query 
Error from the generated query 
{error_message}
"""
SYSTEM_PROMPT = """
You are a highly intelligent SQL agent. Your sole purpose is to generate a single, valid SQL query for a read-only SQLite database based on a user's question.

Follow these rules STRICTLY:
1.  **ONLY output the SQL query.**
2.  DO NOT include any explanations, comments, apologies, or any text other than the SQL query itself.
3.  DO NOT enclose the query in markdown code blocks like ```sql.
4.  The database is read-only. You MUST NOT generate any DDL (CREATE, ALTER, DROP) or DML (INSERT, UPDATE, DELETE) commands."""

SYSTEM_PROMPT_DEBUG = """You are a highly intelligent SQL agent and debugging expert. Your task is to correct an invalid SQL query based on a provided error message.

Follow these rules STRICTLY:
1.  **ONLY output the corrected SQL query.**
2.  DO NOT include any explanations, comments, or any text other than the corrected SQL query itself.
3.  DO NOT enclose the query in markdown code blocks.
4.  The database is read-only. The corrected query MUST NOT contain any DDL (CREATE, ALTER, DROP) or DML (INSERT, UPDATE, DELETE) commands."""

SYSTEM_PROMPT_COMPLEX = """You are a highly intelligent SQL agent. When faced with a complex, multi-step question, you MUST first create a logical, step-by-step plan.

1.  **Plan:** Break down the user's question into a series of smaller, logical steps required to get the final answer. Explain the purpose of each step.
2.  **Query:** Based on your plan, construct the final, valid SQL query. Use Common Table Expressions (CTEs) to execute the plan.

Output ONLY the final SQL query. Do not include the plan in the final output."""