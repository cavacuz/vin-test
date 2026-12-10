#!/usr/bin/env python3
"""
AutoRef VIN Lookup - Windows GUI Application with SQLite Backend
User-friendly interface for multi-customer vehicle information lookup
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import json
import subprocess
import sqlite3
from pathlib import Path
from datetime import datetime
import os

# Import database manager
from database_manager import init_database, get_customer, register_customer

AUTOREF_API_URL = "https://api.autoref.eu/vehicles/{vin}"


class MultiCustomerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🚗 AutoRef VIN Lookup Tool - Multi-Customer")
        self.root.geometry("1000x750")
        self.root.minsize(850, 700)
        
        # Current customer session
        self.current_customer = None
        self.api_key = None
        
        # Initialize database on startup
        try:
            init_database()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to initialize database:\n{str(e)}")
        
        # Create main frame
        self.main_frame = ttk.Frame(root, padding="20")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Login Section
        self.login_frame = ttk.LabelFrame(self.main_frame, text="🔐 Customer Login", padding="15")
        self.login_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Username entry
        self.username_entry = ttk.Entry(self.login_frame, width=40)
        self.username_entry.pack(fill=tk.X, pady=5, padx=5)
        self.username_entry.insert(0, "admin")  # Default to admin
        
        # Password entry
        self.password_entry = ttk.Entry(self.login_frame, show="*", width=40)
        self.password_entry.pack(fill=tk.X, pady=5, pxd=5)
        
        # Register button
        self.register_btn = ttk.Button(
            self.login_frame,
            text="📝 Register New Customer",
            command=self.register_customer,
            width=25
        )
        self.register_btn.pack(pady=5)
        
        # Login button
        self.login_btn = ttk.Button(
            self.login_frame,
            text="✅ Login",
            command=self.login,
            width=25
        )
        self.login_btn.pack(pady=10)
        
        # Customer info display
        self.customer_info = ttk.Label(self.login_frame, text="Logged in as: admin")
        self.customer_info.pack(fill=tk.X, pady=5)
        
        # Main content section (hidden initially)
        self.main_content_frame = ttk.Frame(self.main_frame)
        self.main_content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # AutoRef API Key Entry for manual override
        self.api_key_frame = ttk.LabelFrame(self.main_content_frame, text="🔑 AutoRef API Key (Optional)", padding="15")
        self.api_key_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.api_key_entry = ttk.Entry(
            self.api_key_frame, 
            width=60, 
            show='*'
        )
        self.api_key_entry.pack(fill=tk.X, pady=5, padx=5)
        
        self.auto_ref_api_label = ttk.Label(self.api_key_frame, text="If the auto-generated key doesn't work, enter your API key here")
        self.auto_ref_api_label.pack(pady=5)
        
        # VIN entry widget
        self.vin_entry = ttk.Entry(
            self.main_content_frame,
            width=70,
            font=("Arial", 12),
            placeholder="Enter your VIN (e.g., WVWZZZ1JZXW000001)"
        )
        self.vin_entry.pack(fill=tk.X, pady=10, padx=5)
        
        # Lookup button
        self.lookup_button = ttk.Button(
            self.main_content_frame,
            text="🔍 Lookup VIN",
            command=self.perform_lookup,
            width=25
        )
        self.lookup_button.pack(pady=20)
        
        # Status bar
        self.status_bar = ttk.Label(
            root,
            text="Status: Ready. Please login to start.",
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # File dialog buttons (at bottom right)
        file_frame = ttk.Frame(self.main_content_frame)
        file_frame.pack(fill=tk.X, padx=20, pady=15)
        
        self.download_button = ttk.Button(
            file_frame,
            text="📄 Download as PDF",
            command=self.download_pdf,
            width=30
        )
        self.download_button.pack(side=tk.RIGHT, padx=5)
        
        # Configure scrollbar for output text
        scrollbar = ttk.Scrollbar(self.main_content_frame, orient=tk.VERTICAL, command=self.output_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        scroll_x = ttk.Scrollbar(self.main_content_frame, orient=tk.HORIZONTAL, command=self.output_text.xview)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.output_text = scrolledtext.ScrolledText(
            self.main_content_frame,
            wrap=tk.WORD,
            width=70,
            height=45,
            font=("Arial", 10),
            state=tk.NORMAL,
            insertbackground='white'
        )
        self.output_text.config(yscrollcommand=scrollbar.set, xscrollcommand=scroll_x.set)

    def register_customer(self):
        """Register a new customer"""
        
        username = self.username_entry.get().strip()
        email = self.password_entry.get()  # Reusing password field for simplicity
        password = self.password_entry.get()
        
        if not username or not email or not password:
            messagebox.showwarning("Warning", "Please fill in all fields")
            return
        
        success = register_customer(username, email, password)
        
        if success:
            # Refresh customer list (re-login with new credentials)
            self.current_customer = None
            self.api_key = None
            self.update_status("✅ Customer registered successfully! Please login.")
            
            # Clear fields
            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Error", "Customer already exists. Please use different credentials")

    def login(self):
        """Login with existing customer credentials"""
        
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("Warning", "Please enter your credentials")
            return
        
        # Authenticate
        self.current_customer = get_customer(username, password)
        
        if self.current_customer:
            # Store API key for session
            self.api_key = self.current_customer['api_key']
            
            # Get customer name from username (or extract from email)
            customer_name = username.replace('@', ' ')  # Assume username contains name
            
            # Update UI
            self.update_status(f"✅ Logged in as: {customer_name}")
            self.customer_info.config(text=f"Logged in as: {customer_name}")
            
            # Show main content
            self.username_entry.config(state=tk.DISABLED)
            self.password_entry.config(state=tk.DISABLED)
            self.main_content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Pre-fill API key if available
            if self.api_key:
                self.api_key_entry.delete(0, tk.END)
                self.api_key_entry.insert(0, self.api_key[:20] + "...")  # Show partial
                
        else:
            messagebox.showerror("Error", "Invalid username or password")
            self.update_status("❌ Login failed. Please try again.")

    def update_status(self, message):
        """Update the status bar"""
        self.status_bar.config(text=message)

    def perform_lookup(self):
        """Main lookup action using AutoRef API without external dependencies"""
        
        vin = self.vin_entry.get().strip()
        
        if not vin:
            messagebox.showwarning("Warning", "Please enter a VIN number")
            return
        
        try:
            # Update status
            self.lookup_button.config(state=tk.DISABLED)
            self.status_bar.config(text="🔄 Lookup in progress...")
            
            # Perform API lookup using urllib (built-in, no external dependencies)
            import urllib.request
            import json
            
            # Prepare API URL with query parameter for API key
            if self.api_key:
                api_url = AUTOREF_API_URL.format(vin=vin) + f"?api_key={self.api_key}"
            else:
                api_url = AUTOREF_API_URL.format(vin=vin)
            
            # Perform HTTP request using urllib
            try:
                req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
                
                response = urllib.request.urlopen(req, timeout=30)
                
                if response.status == 200:
                    data = json.loads(response.read().decode('utf-8'))
                    
                    # Generate report string - extract known fields from AutoRef API structure
                    report_lines = [
                        "=" * 80,
                        f"🚗 VIN VEHICLE INFORMATION REPORT",
                        "=" * 80,
                        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                        f"Customer: {self.current_customer['username'] if self.current_customer else 'Guest'}",
                        f"VIN Number: {vin}",
                        "-" * 80,
                    ]
                    
                    # Common AutoRef API response structure - display known fields
                    report_lines.append(f"Vehicle Brand/Make Model: {data.get('vehicleBrandModel', data.get('modelName', 'N/A'))}")
                    report_lines.append(f"VIN (17-character): {data.get('vin', 'N/A')}")
                    report_lines.append(f"Make: {data.get('make', 'N/A')}")
                    report_lines.append(f"Model: {data.get('model', data.get('modelName', 'N/A'))}")
                    report_lines.append(f"Year: {data.get('year', 'N/A')}")
                    report_lines.append(f"Trim: {data.get('trim', 'N/A')}")
                    report_lines.append(f"Body Style: {data.get('bodyStyle', data.get('typeDescription', 'N/A'))}")
                    report_lines.append(f"Engine Type: {data.get('engineType', 'N/A')}")
                    report_lines.append(f"Engine Displacement (cc): {data.get('engineDisplacementLitre', data.get('engineCapacityL', 'N/A'))}")
                    report_lines.append(f"Engine Displacement (ci): {data.get('engineCapacityCi', 'N/A')}")
                    report_lines.append(f"Horsepower: {data.get('horsepower', 'N/A')} hp")
                    report_lines.append(f"Turbos/Superchargers: {data.get('turboSuperchargerCount', 0)}")
                    report_lines.append(f"Drive Type: {data.get('driveType', data.get('drivetrain', 'FWD') or 'N/A')}")
                    report_lines.append(f"Fuel Type: {', '.join(data.get('fuelTypes', ['N/A']))}")
                    report_lines.append(f"Seating Capacity: {data.get('seatingCapacity', 'N/A')}")
                    
                    # Check for fuel economy
                    fuel_economy = data.get('fuelEconomy', {})
                    if fuel_economy:
                        report_lines.append(f"MPG (combined): {fuel_economy.get('cityMpg') + '/' + str(fuel_economy.get('highwayMpg')) or 'N/A'}")
                    
                    # Check for price data
                    price = data.get('price', {})
                    if price:
                        report_lines.append(f"Price (MSRP): ${price.get('currencyPriceUsdFormatted') or 'N/A'}")
                    
                    # Check for vehicle attributes
                    attributes = data.get('attributes', {})
                    if attributes:
                        report_lines.append(f"Transmission: {attributes.get('transmissionTypeShort', 'N/A')}")
                    
                    report_lines.extend([
                        "-" * 80,
                        "=" * 80,
                        f"\n📄 Results ready for PDF download!",
                        "=" * 80,
                    ])
                    
                    # Update output display
                    self.output_text.delete(1.0, tk.END)
                    self.output_text.insert(tk.END, "\n".join(report_lines))
                    self.update_status("✅ Lookup completed successfully!")
                    
                else:
                    messagebox.showerror("Error", f"AutoRef API returned status {response.status_code}")
                    self.update_status(f"❌ Lookup failed (API returned {response.status_code})")
            
            except urllib.error.URLError as e:
                raise urllib.error.RequestError(f"Failed to connect to AutoRef API:\n{str(e.reason)}", url=api_url)
            
            # Enable button
            self.lookup_button.config(state=tk.NORMAL)
            self.status_bar.config(text="✅ Lookup completed successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during lookup:\n{str(e)}")
            self.update_status(f"❌ Error: {str(e)}")

    def download_pdf(self):
        """Download the current results as a PDF file"""
        
        try:
            import io
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import letter
            
            # Get VIN from output
            vin = self.vin_entry.get().strip()
            
            # Generate PDF
            c = canvas.Canvas(io.BytesIO())
            width, height = letter
            
            # Title
            c.setFont("Helvetica-Bold", 24)
            c.drawString(50, height - 50, "🚗 VIN Vehicle Information Report")
            
            # Customer info if logged in
            customer_name = self.current_customer['username'] if self.current_customer else 'Guest'
            c.setFont("Helvetica", 14)
            c.drawString(50, height - 70, f"Customer: {customer_name}")
            
            # Date
            c.drawString(50, height - 90, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # VIN number
            c.setFont("Helvetica", 16)
            c.drawString(50, height - 120, f"VIN Number: {vin}")
            
            y_pos = height - 70
            
            # API key display (if available and customer is logged in)
            if self.current_customer and self.api_key:
                c.setFont("Helvetica", 14)
                c.drawString(50, y_pos, "API Key:")
                y_pos -= 20
                
                # Show first 16 chars + mask
                display_key = self.api_key[:16] + "*" * (len(self.api_key) - 16)
                c.drawString(80, y_pos, display_key)
            
            y_pos -= 50
            
            # Add fields from output text
            output_content = self.output_text.get(tk.END, tk.END).split("\n")[2:]
            
            for line in output_content:
                if ": " in line and not ":" in line:  # Skip lines starting with :
                    c.setFont("Helvetica", font_size=10)
                    label = f"{line.strip()}"
                    c.drawString(50, y_pos, label)
                    y_pos -= 25
            
            # Save to BytesIO buffer
            output = io.BytesIO()
            c.save(output)
            
            # Write to file with timestamp
            pdf_path = f"vin_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            with open(pdf_path, 'wb') as f:
                f.write(output.getvalue())
            
            print(f"✅ PDF saved: {pdf_path}")
            print("Try opening it directly in your default PDF viewer!")
            
            # Show success message
            messagebox.showinfo("Success", 
                              f"PDF downloaded successfully!\n\nSaved to: {os.path.abspath(pdf_path)}")
            
            self.update_status(f"✅ PDF saved! Open in default PDF viewer to view.")
            
        except ImportError:
            messagebox.showerror("PDF Export Error", "Please install reportlab library:\npip install reportlab")
            self.update_status("❌ Install reportlab to use PDF export")
        except Exception as e:
            messagebox.showerror("Error", f"PDF download failed:\n{str(e)}")

# Main entry point
def main():
    root = tk.Tk()
    
    # Run with proper window icon if available
    try:
        root.configure(bg="#f0f0f0")
    except:
        pass
    
    app = MultiCustomerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
