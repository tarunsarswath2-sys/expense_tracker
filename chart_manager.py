import tkinter as tk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class ChartManager:
    def __init__(self, parent_frame):
        self.parent_frame = parent_frame
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.figure.patch.set_facecolor('#2b2b2b') # dark background
        
        self.ax = self.figure.add_subplot(111)
        self.ax.set_facecolor('#2b2b2b')
        self.ax.tick_params(colors='white')
        self.ax.spines['bottom'].set_color('white')
        self.ax.spines['top'].set_color('white') 
        self.ax.spines['right'].set_color('white')
        self.ax.spines['left'].set_color('white')
        
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.parent_frame)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True)

    def update_chart(self, grouped_data):
        self.ax.clear()
        
        if not grouped_data:
            self.ax.text(0.5, 0.5, 'No Data', color='white', ha='center', va='center')
        else:
            categories = list(grouped_data.keys())
            amounts = list(grouped_data.values())
            
            bars = self.ax.bar(categories, amounts, color='#4caf50')
            self.ax.set_title('Expenses by Category', color='white')
            self.ax.set_ylabel('Total Amount', color='white')
            
            # Add values on top of bars
            for bar in bars:
                yval = bar.get_height()
                self.ax.text(bar.get_x() + bar.get_width()/2, yval, f'{yval:.2f}', 
                             ha='center', va='bottom', color='white')
                
        self.figure.tight_layout()
        self.canvas.draw()
