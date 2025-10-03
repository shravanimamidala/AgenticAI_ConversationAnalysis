import dash
from dash import html, dcc, Output, Input, State, dash_table
import subprocess, os, json
from flask import send_from_directory

app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = "Conversational Call Analyzer"

# 📁 Serve transcript and audio files
@app.server.route('/transcripts/<path:filename>')
def serve_transcript(filename):
    return send_from_directory(os.path.join(os.getcwd(), 'transcripts'), filename)

@app.server.route('/input/<path:filename>')
def serve_input_files(filename):
    return send_from_directory(os.path.join(os.getcwd(), 'input'), filename)

# 🎨 Layout
app.layout = html.Div(
    style={'backgroundColor': '#ecf5fc', 'fontFamily': 'Segoe UI, sans-serif', 'padding': '40px'},
    children=[
        html.H1(" Conversational Call Analyzer", style={
            'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': '40px'
        }),

        html.Div([
            dcc.Input(id='url-input', type='text', placeholder='Paste Metadata URL...', style={
                'width': '60%', 'padding': '12px', 'borderRadius': '6px',
                'border': '1px solid #ccc', 'fontSize': '16px'
            }),
            html.Button(' Submit', id='submit-btn', style={
                'marginLeft': '10px', 'padding': '12px 20px', 'backgroundColor': '#3498db',
                'color': 'white', 'border': 'none', 'borderRadius': '6px', 'fontSize': '16px', 'cursor': 'pointer'
            }),
            html.Button(' Reset', id='reset-btn', style={
                'marginLeft': '10px', 'padding': '12px 20px', 'backgroundColor': '#e74c3c',
                'color': 'white', 'border': 'none', 'borderRadius': '6px', 'fontSize': '16px', 'cursor': 'pointer'
            }),
        ], style={'display': 'flex', 'justifyContent': 'center', 'marginBottom': '30px'}),

        dcc.Loading(
            id="loading-spinner",
            type="circle",
            children=html.Div(id='log-output', style={
                'backgroundColor': '#ffffff', 'border': '1px solid #dce0e5',
                'borderRadius': '8px', 'padding': '20px', 'whiteSpace': 'pre-wrap',
                'color': '#2c3e50', 'fontSize': '14px', 'marginBottom': '20px',
                'boxShadow': '0px 1px 4px rgba(0, 0, 0, 0.1)'
            })
        ),

        html.Div(id='summary-section', style={'textAlign': 'center', 'marginBottom': '20px'}),
        html.Div(id='table-div')
    ]
)

# 🧠 Trigger crew.py and show logs
@app.callback(
    Output('log-output', 'children'),
    Output('summary-section', 'children'),
    Input('submit-btn', 'n_clicks'),
    State('url-input', 'value'),
    prevent_initial_call=True
)
def run_main_script(n_clicks, url):
    if not url:
        return "⚠️ Please enter a valid URL.", dash.no_update

    command = [r".venv\Scripts\python.exe", "crew.py", url]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    logs = ""
    while True:
        line = process.stdout.readline()
        if line == '' and process.poll() is not None:
            break
        if line:
            logs += line

    if not os.path.exists("metadata.json"):
        return logs + "\n❌ metadata.json not found.", dash.no_update

    return logs + "\n✅ Processing complete!", html.Button("📂 Show Summary", id="show-summary-btn", n_clicks=0, style={
        'padding': '10px 24px', 'fontSize': '16px', 'color': '#ffffff',
        'backgroundColor': '#27ae60', 'border': 'none', 'borderRadius': '6px',
        'cursor': 'pointer', 'marginTop': '10px'
    })

# 📋 Display metadata as styled table
@app.callback(
    Output('table-div', 'children'),
    Input('show-summary-btn', 'n_clicks'),
    prevent_initial_call=True
)
def display_summary(n_clicks):
    if not os.path.exists("metadata.json"):
        return "⚠️ metadata.json is missing."

    with open("metadata.json", "r", encoding="utf-8") as f:
        metadata = json.load(f)

    # Add preview and links
    for entry in metadata:
        #entry["Transcript Preview"] = entry["transcript"][:120] + "..." if entry.get("transcript") else ""
        #entry["Summary Preview"] = entry["summary"][:120] + "..." if entry.get("summary") else ""
        entry["📝 Transcript"] = f"[Download Transcript]({entry.get('transcript_link')})"
        entry["🔊 Audio"] = f"[Download Audio]({entry.get('audio_link')})"
        #summary_path = f"/input/{os.path.basename(entry['filename'])}_summary.txt"
        filename = entry['filename']
        base_name = os.path.basename(filename).replace('.mp3', '')
        summary_path = f"/input/{base_name}_summary.txt"
        print(summary_path)
        entry["🧠 Summary"] = f"[Download Summary]({summary_path})"
        #input/93912843_1_summary.txt
    columns = [
        {"name": k, "id": k, "presentation": "markdown"}
        for k in ["id", "user", "call_date", "call_length", "call_type",
                  "📝 Transcript", "🔊 Audio", "🧠 Summary"]
    ]

    table = dash_table.DataTable(
        columns=columns,
        data=metadata,
        page_size=10,
        style_table={'overflowX': 'auto', 'backgroundColor': '#ffffff', 'borderRadius': '6px'},
        style_header={'backgroundColor': '#ecf0f1', 'fontWeight': 'bold', 'border': 'none'},
        style_cell={
            'textAlign': 'left', 'padding': '10px', 'whiteSpace': 'normal',
            'height': 'auto', 'border': 'none', 'color': '#2c3e50', 'fontSize': '14px'
        }
    )

    return html.Div([
        html.H4("📋 Summary & Metadata Table", style={'textAlign': 'center', 'marginBottom': '20px'}),
        table
    ])

# 🏁 Run server
if __name__ == '__main__':
    app.run(debug=True)