import csv
import json
import os
import argparse
from html import escape

def csv_to_html(csv_file, output_file=None, title="CSV Data"):
    """
    Convert a CSV file to a standalone HTML file with embedded data
    
    Args:
        csv_file (str): Path to the CSV file
        output_file (str, optional): Path to the output HTML file. If None, uses the CSV filename with .html extension
        title (str, optional): Title for the HTML page
    """
    if output_file is None:
        output_file = os.path.splitext(csv_file)[0] + '.html'
    
    # Read CSV data
    data = []
    with open(csv_file, 'r', encoding='utf-8') as f:
        csv_reader = csv.DictReader(f)
        for row in csv_reader:
            data.append(row)
    
    # Generate table headers
    def generate_table_headers(data):
        if not data:
            return ""
        headers = []
        for key in data[0].keys():
            headers.append(f'<th>{escape(key)}</th>')
        return "\n                    ".join(headers)

    # Generate table cells JavaScript code
    def generate_table_cells():
        if not data:
            return ""
        cells = []
        for key in data[0].keys():
            if key.lower() == 'url':
                cells.append(f'html += `<td class="url-column"><a href="${{row["{key}"]}}" target="_blank">${{row["{key}"] || ""}}</a></td>`;')
            elif key.lower() in ['title', 'header']:
                cells.append(f'html += `<td class="title-column">${{row["{key}"] || ""}}</td>`;')
            elif key.lower() in ['meta_description', 'meta_keywords', 'description', 'keywords']:
                cells.append(f'html += `<td class="meta-column">${{row["{key}"] || ""}}</td>`;')
            elif key.lower() in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                cells.append(f'html += `<td class="headings-column">${{row["{key}"] || ""}}</td>`;')
            else:
                cells.append(f'html += `<td>${{row["{key}"] || ""}}</td>`;')
        return "\n                ".join(cells)

    # Create HTML template
    html_template = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escape(title)}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            color: #333;
        }}
        h1 {{
            color: #2c3e50;
            text-align: center;
            margin-bottom: 30px;
        }}
        .container {{
            margin: 0 auto;
            overflow-x: auto;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
            font-size: 14px;
        }}
        th, td {{
            padding: 10px;
            border: 1px solid #ddd;
            text-align: left;
            vertical-align: top;
        }}
        th {{
            background-color: #f2f2f2;
            position: sticky;
            top: 0;
        }}
        tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        tr:hover {{
            background-color: #f1f1f1;
        }}
        .url-column {{
            max-width: 250px;
            word-break: break-all;
        }}
        .title-column {{
            max-width: 200px;
        }}
        .meta-column {{
            max-width: 250px;
        }}
        .headings-column {{
            max-width: 300px;
        }}
        .pagination {{
            display: flex;
            justify-content: center;
            margin-top: 20px;
        }}
        .pagination button {{
            padding: 8px 16px;
            margin: 0 5px;
            cursor: pointer;
            background-color: #4CAF50;
            color: white;
            border: none;
            border-radius: 4px;
        }}
        .pagination button:hover {{
            background-color: #45a049;
        }}
        .pagination button:disabled {{
            background-color: #cccccc;
            cursor: not-allowed;
        }}
        .search {{
            margin-bottom: 20px;
            display: flex;
            justify-content: space-between;
        }}
        .search input {{
            padding: 8px;
            width: 300px;
            border: 1px solid #ddd;
            border-radius: 4px;
        }}
        .stats {{
            margin-bottom: 20px;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{escape(title)}</h1>
        
        <div class="search">
            <input type="text" id="searchInput" placeholder="Search in table...">
            <div>
                <label for="rowsPerPage">Rows per page:</label>
                <select id="rowsPerPage">
                    <option value="10">10</option>
                    <option value="25" selected>25</option>
                    <option value="50">50</option>
                    <option value="100">100</option>
                </select>
            </div>
        </div>
        
        <div class="stats" id="stats"></div>
        
        <table id="dataTable">
            <thead>
                <tr>
                    <th>#</th>
                    {generate_table_headers(data)}
                </tr>
            </thead>
            <tbody id="tableBody">
                <!-- Data will be loaded with JavaScript -->
            </tbody>
        </table>
        
        <div class="pagination" id="pagination"></div>
    </div>

    <script>
        // CSV data (converted to JavaScript array)
        const csvData = {json.dumps(data, ensure_ascii=False)};

        // Variables for pagination
        let currentPage = 1;
        let rowsPerPage = 25;
        let filteredData = [...csvData];

        // Function to display data
        function displayData() {{
            const tableBody = document.getElementById('tableBody');
            tableBody.innerHTML = '';
            
            // Calculate start and end indices for current page
            const startIndex = (currentPage - 1) * rowsPerPage;
            const endIndex = Math.min(startIndex + rowsPerPage, filteredData.length);
            
            // Display data for current page
            for (let i = startIndex; i < endIndex; i++) {{
                const row = filteredData[i];
                const tr = document.createElement('tr');
                
                let html = `<td>${{i + 1}}</td>`;
                {generate_table_cells()}
                tr.innerHTML = html;
                
                tableBody.appendChild(tr);
            }}
            
            // Update statistics
            updateStats();
            
            // Update pagination
            updatePagination();
        }}
        
        // Function to update statistics
        function updateStats() {{
            const stats = document.getElementById('stats');
            const totalPages = Math.ceil(filteredData.length / rowsPerPage);
            const startIndex = (currentPage - 1) * rowsPerPage + 1;
            const endIndex = Math.min(startIndex + rowsPerPage - 1, filteredData.length);
            
            stats.textContent = `Showing ${{startIndex}}-${{endIndex}} of ${{filteredData.length}} records (Total pages: ${{totalPages}})`;
        }}
        
        // Function to update pagination
        function updatePagination() {{
            const pagination = document.getElementById('pagination');
            pagination.innerHTML = '';
            
            const totalPages = Math.ceil(filteredData.length / rowsPerPage);
            
            // "Previous" button
            const prevButton = document.createElement('button');
            prevButton.textContent = 'Previous';
            prevButton.disabled = currentPage === 1;
            prevButton.addEventListener('click', () => {{
                if (currentPage > 1) {{
                    currentPage--;
                    displayData();
                }}
            }});
            pagination.appendChild(prevButton);
            
            // Display page numbers (maximum 5)
            const maxVisiblePages = 5;
            let startPage = Math.max(1, currentPage - Math.floor(maxVisiblePages / 2));
            let endPage = Math.min(totalPages, startPage + maxVisiblePages - 1);
            
            if (endPage - startPage + 1 < maxVisiblePages) {{
                startPage = Math.max(1, endPage - maxVisiblePages + 1);
            }}
            
            for (let i = startPage; i <= endPage; i++) {{
                const pageButton = document.createElement('button');
                pageButton.textContent = i;
                pageButton.disabled = i === currentPage;
                pageButton.addEventListener('click', () => {{
                    currentPage = i;
                    displayData();
                }});
                pagination.appendChild(pageButton);
            }}
            
            // "Next" button
            const nextButton = document.createElement('button');
            nextButton.textContent = 'Next';
            nextButton.disabled = currentPage === totalPages;
            nextButton.addEventListener('click', () => {{
                if (currentPage < totalPages) {{
                    currentPage++;
                    displayData();
                }}
            }});
            pagination.appendChild(nextButton);
        }}
        
        // Function for filtering data
        function filterData() {{
            const searchInput = document.getElementById('searchInput');
            const searchTerm = searchInput.value.toLowerCase();
            
            filteredData = csvData.filter(row => {{
                return Object.values(row).some(value => 
                    value && value.toString().toLowerCase().includes(searchTerm)
                );
            }});
            
            currentPage = 1;
            displayData();
        }}
        
        // Handler for rows per page change
        document.getElementById('rowsPerPage').addEventListener('change', function() {{
            rowsPerPage = parseInt(this.value);
            currentPage = 1;
            displayData();
        }});
        
        // Search handler
        document.getElementById('searchInput').addEventListener('input', filterData);
        
        // Initialization
        displayData();
    </script>
</body>
</html>'''
    
    # Write HTML file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_template)
    
    print(f"Converted {csv_file} to {output_file}")
    return output_file

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Convert CSV to standalone HTML with data table')
    parser.add_argument('csv_file', help='Path to the CSV file')
    parser.add_argument('--output', '-o', help='Path to the output HTML file')
    parser.add_argument('--title', '-t', default='CSV Data', help='Title for the HTML page')
    
    args = parser.parse_args()
    
    csv_to_html(args.csv_file, args.output, args.title)