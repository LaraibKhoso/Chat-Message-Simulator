import tkinter as tk
from tkinter import ttk 

from app.core import ChatEngine, MessageFactory, Observer 

from app.core import ReadStatusDecorator, StyleInfoDecorator 

class ChatApp(Observer): 
    def __init__(self, master):
        self.master = master
        
        # --- Dark Mode Colors ---
        self.bg_color = '#2e2e2e'
        self.fg_color = '#ffffff'

        # Fixed color definitions
        self.developer_color = '#4caf50' # Green
        self.user_partner_color = '#ffb347' # Orange
        self.input_bg = '#3e3e3e'
        
        # --- User/Session Info (General Roles - App User is logged in) ---
        self.current_user_id = "(App User)" 
        self.session_partner = "(App Developer)"
        self.current_session_id = "app_support_chat"
        
        self.user_color = self.user_partner_color     
        self.partner_color_alias = self.developer_color 
        # -----------------------------------------------------------------
        
        master.title("App Support Chat - Design Patterns Demo") 
        master.config(bg=self.bg_color)
        master.geometry("800x600")
        master.resizable(True, True)

        # --- Layout (Frames) ---
        main_frame = tk.Frame(master, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # A. Session Frame (Left Panel) 
        self.session_frame = tk.Frame(main_frame, width=200, bg=self.input_bg, relief=tk.RIDGE)
        self.session_frame.pack(side=tk.LEFT, fill=tk.Y)
        self.session_frame.pack_propagate(False) 
        
        tk.Label(self.session_frame, text="Active Support Sessions", bg=self.input_bg, fg=self.fg_color, font=('Arial', 12, 'bold')).pack(pady=10)

        # B. Chat Container (Right Panel)
        chat_container = tk.Frame(main_frame, bg=self.bg_color)
        chat_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Header Label
        self.header_label = tk.Label(
            chat_container, 
            text=f"Logged in as: {self.current_user_id} | Chatting with: {self.session_partner}", 
            bg=self.input_bg, 
            fg=self.fg_color, 
            font=('Arial', 12, 'bold')
        )
        self.header_label.pack(side=tk.TOP, fill=tk.X, padx=0, pady=(0, 2)) 

        self.chat_display = tk.Text(
            chat_container, 
            wrap=tk.WORD, 
            state=tk.DISABLED, 
            bg='#1e1e1e', 
            fg=self.fg_color,
            font=('Consolas', 11) 
        )
        self.chat_display.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=(2, 2))
        
        self.configure_tags()

        input_frame = tk.Frame(chat_container, height=50, bg=self.bg_color)
        input_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=(2, 5))
        
        self.input_field = tk.Entry(input_frame, font=('Arial', 12), bg=self.input_bg, fg=self.fg_color, insertbackground=self.fg_color)
        self.input_field.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4)
        
        self.system_button = tk.Button(input_frame, text="System Alert", command=self.send_system_message_demo, bg='#8b0000', fg='white', font=('Arial', 10, 'bold'))
        self.system_button.pack(side=tk.RIGHT, padx=(5, 0))

        self.send_button = tk.Button(input_frame, text="Send", command=self.send_user_message, bg='#00008b', fg='white', font=('Arial', 10, 'bold'))
        self.send_button.pack(side=tk.RIGHT, padx=(5, 0))

        # --- CORE LOGIC CONNECTION ---
        self.engine = ChatEngine() 
        self.engine.register_observer(self) 
        
        self.engine.create_new_session(self.current_session_id, [self.current_user_id, self.session_partner])
        
        
        # --- INITIAL MESSAGES (App User logged in, Developer welcomes) ---
        
        self.engine.send_message(
            self.current_session_id, 
            MessageFactory.create_message("text", f"Welcome! Thank you for logging in. How can the {self.session_partner} team assist you today?", sender=self.session_partner)
        )

        self.engine.send_message(
            self.current_session_id, 
            MessageFactory.create_message("text", "The latest update caused my profile picture upload feature to stop working.", sender=self.current_user_id)
        )
        
        # 3. Developer (Partner) responds
        self.engine.send_message(
            self.current_session_id, 
            MessageFactory.create_message("text", "We're checking the log files now. Is the image processing module using the Decorator pattern for filter application?", sender=self.session_partner)
        )

        # 4. App User (Current User) gives a suggestion/feedback
        self.engine.send_message(
            self.current_session_id, 
            MessageFactory.create_message("text", "I suggest using the Factory pattern for creating different notification types (email/push/SMS).", sender=self.current_user_id)
        )
        # -----------------------------------------------------------------


    def configure_tags(self):
        """Define styling tags for the Tkinter Text widget."""
        self.chat_display.tag_configure('bold', font=('Consolas', 11, 'bold'))
        self.chat_display.tag_configure('partner_color', foreground=self.partner_color_alias) 
        self.chat_display.tag_configure('user_color', foreground=self.user_color) 
        self.chat_display.tag_configure('time', foreground='#888888') 
        self.chat_display.tag_configure('sender_tag', font=('Consolas', 11, 'bold')) 

    def send_user_message(self):
        """Send message from the current user (App User)."""
        content = self.input_field.get()
        if content.strip():
            new_msg = MessageFactory.create_message("text", content, sender=self.current_user_id)
            self.engine.send_message(self.current_session_id, new_msg)
            self.input_field.delete(0, tk.END)

    def send_system_message_demo(self):
        """Send a demo System Message."""
        demo_msg = MessageFactory.create_message("system", "*** CRITICAL: Database connection instability detected. Auto-recovery initiated. ***")
        self.engine.send_message(self.current_session_id, demo_msg)

    def update(self, event_type: str, data: dict):
        """Observer method: triggered by the ChatEngine."""
        if event_type == "new_message" and data['session_id'] == self.current_session_id:
            message = data['message']
            self.display_message(message)

    def display_message(self, message):
        """Display the message content and apply styling tags."""
        self.chat_display.config(state=tk.NORMAL) 
        
        time_tag = message.timestamp
        
        # --- DECORATOR APPLICATION ---
        
        if message.sender == "System":
            # System Messages
            content_to_show = message.get_display_content()
            color_tag = 'partner_color' 
            
            self.chat_display.insert(tk.END, f"[{time_tag}] ", 'time')
            self.chat_display.insert(tk.END, content_to_show + "\n", color_tag)
            
        else:
            # User (App User) and Partner (App Developer) Messages
            
            decorated_message = ReadStatusDecorator(message)
            decorated_message = StyleInfoDecorator(decorated_message, 'bold')
            
            content_with_tag_info = decorated_message.get_display_content()
            tag_name = content_with_tag_info[1:content_with_tag_info.find('>')] 
            
            # --- Remove Sender prefix from content ---
            content_raw = content_with_tag_info[content_with_tag_info.find('>')+1:]
            sender_prefix = f"{message.sender}: "
            if content_raw.startswith(sender_prefix):
                 content_to_show = content_raw[len(sender_prefix):]
            else:
                 content_to_show = content_raw 
            # ----------------------------------------
            
            color_tag = 'user_color' if message.sender == self.current_user_id else 'partner_color'

            # --- INSERTION ---
            
            self.chat_display.insert(tk.END, f"{message.sender}", 'sender_tag') 
            
            self.chat_display.insert(tk.END, f" [{time_tag}]", 'time') 
            
            self.chat_display.insert(tk.END, ": " + content_to_show + "\n", [tag_name, color_tag])


        self.chat_display.see(tk.END) 
        self.chat_display.config(state=tk.DISABLED)