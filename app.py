import os
import dash
from dash import dcc, html
from dash.dependencies import Output, Input
import plotly.graph_objs as go
import pandas as pd
from datetime import datetime

# Path to residuals file and log file
RESIDUAL_FILE = 'postProcessing/residuals/0/solverInfo.dat'
LOG_FILE = 'log.fan'  # Change to 'log.pimpleFoam' or other if needed

def read_residuals(file_path):
    """Parse solverInfo.dat into a Pandas DataFrame."""
    if not os.path.exists(file_path):
        print(f"File {file_path} not found yet, waiting...")
        return pd.DataFrame()

    try:
        # Read header to dynamically detect columns
        with open(file_path, 'r') as f:
            lines = f.readlines()
            print(f"File content (first 500 chars) at {datetime.now()}:\n{''.join(lines)[:500]}")
            header = next((line for line in lines if line.startswith('#') and 'Time' in line), None)
            if not header:
                print(f"No valid header found in {file_path}")
                return pd.DataFrame()
            columns = header.strip('#').strip().split()

        # Read file with explicit tab separator
        df = pd.read_csv(file_path, sep='\t', comment='#', skip_blank_lines=True, names=columns, skiprows=2)
        df.columns = df.columns.str.strip()

        # Select columns related to final residuals
        residual_columns = ['Time'] + [col for col in df.columns if '_final' in col]
        df = df[residual_columns]

        # Aggregate vector fields (e.g., Ux_final, Uy_final, Uz_final -> U)
        aggregated_df = pd.DataFrame({'Time': df['Time']})
        residual_fields = set(col.split('_')[0] for col in df.columns if '_final' in col)
        for field in residual_fields:
            # For vector fields like U, take the maximum residual across components
            related_cols = [col for col in df.columns if col.startswith(field + '_') and col.endswith('_final')]
            if related_cols:
                aggregated_df[field] = df[related_cols].max(axis=1)

        # Convert columns to numeric, handling errors
        for col in aggregated_df.columns:
            aggregated_df[col] = pd.to_numeric(aggregated_df[col], errors='coerce')

        # Drop rows with NaN in Time
        aggregated_df = aggregated_df.dropna(subset=['Time'])

        print(f"Residuals loaded at {datetime.now()}: {len(aggregated_df)} rows")
        return aggregated_df
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")
        with open(file_path, 'r') as f:
            lines = f.readlines()[:5]
            print("First 5 lines of solverInfo.dat:", lines)
        return pd.DataFrame()

# Initialize Dash app
app = dash.Dash(__name__)

# App layout
app.layout = html.Div([
    html.H1("Real-Time OpenFOAM Residuals Monitoring (fan)"),
    html.H2("Residuals"),
    dcc.Graph(id='residual-plot'),
    html.H3("Simulation Log"),
    html.Div(id='log-output', style={'whiteSpace': 'pre-wrap', 'fontFamily': 'monospace'}),
    html.H3("Debug Info"),
    html.Div(id='debug-output', style={'whiteSpace': 'pre-wrap', 'fontFamily': 'monospace'}),
    dcc.Interval(
        id='interval-component',
        interval=2*1000,  # Update every 2 seconds
        n_intervals=0
    )
])

# Callback for residual plot
@app.callback(
    Output('residual-plot', 'figure'),
    [Input('interval-component', 'n_intervals')]
)
def update_residual_plot(n):
    df = read_residuals(RESIDUAL_FILE)
    if df.empty:
        return {
            'data': [],
            'layout': go.Layout(
                title='No Residual Data Available',
                xaxis={'title': 'Time'},
                yaxis={'title': 'Residual', 'type': 'log'}
            )
        }

    fig = go.Figure()
    for col in df.columns[1:]:  # Skip 'Time'
        fig.add_trace(go.Scatter(
            x=df['Time'],
            y=df[col],
            mode='lines',
            name=col
        ))

    fig.update_layout(
        title='Residuals vs. Iterations',
        xaxis_title='Iteration',
        yaxis_title='Residual',
        yaxis_type='log',
        legend_title='Fields'
    )
    return fig

# Callback for log output
@app.callback(
    Output('log-output', 'children'),
    [Input('interval-component', 'n_intervals')]
)
def update_log(n):
    try:
        with open(LOG_FILE, 'r') as f:
            return f.read()[-2000:]  # Last 2000 chars
    except:
        return f"Log file {LOG_FILE} not found."

# Callback for debug output
@app.callback(
    Output('debug-output', 'children'),
    [Input('interval-component', 'n_intervals')]
)
def update_debug(n):
    debug_info = []
    if not os.path.exists(RESIDUAL_FILE):
        debug_info.append(f"File {RESIDUAL_FILE} not found.")
    else:
        try:
            with open(RESIDUAL_FILE, 'r') as f:
                lines = f.readlines()[:5]
                debug_info.append(f"First 5 lines of {RESIDUAL_FILE}:")
                debug_info.extend(lines)
        except Exception as e:
            debug_info.append(f"Error reading {RESIDUAL_FILE}: {e}")
    return "\n".join(debug_info)

if __name__ == "__main__":
    print("Starting Dash app for residuals... Access at http://127.0.0.1:8050")
    app.run(debug=True, port=8050)
