from importlib.resources import path
import time

from sympy import im
import digitalio
import board
import random
import busio
from PIL import Image, ImageDraw, ImageFont
import socket
from adafruit_rgb_display import gc9a01a


# Have code run in an infinite loop that checks for the states of the LCD
##
BORDER = 20
FONTSIZE = 24
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"
BAUDRATE = 24000000
HOST = "127.0.0.1"
PORT = 1234

class LCD:
    def __init__(self):
#        cs_pin = digitalio.DigitalInOut(board.CE0)
        dc_pin = digitalio.DigitalInOut(board.D25)
        reset_pin = digitalio.DigitalInOut(board.D27)

        spi = busio.SPI(
            clock=board.SCLK,
            MOSI=board.MOSI,
            MISO=None
        )

        # Wait for SPI to be ready 
        while not spi.try_lock():
            pass

        spi.configure(baudrate=BAUDRATE, phase=0, polarity=0)
        spi.unlock()

        self.disp = gc9a01a.GC9A01A(
            spi,
            rotation=0,
            width=240,
            height=240,
            x_offset=0,
            y_offset=0,
            cs=None,
            dc=dc_pin,
            rst=reset_pin,
        )

        self.width = self.disp.width
        self.height = self.disp.height
        self.fonts = {}

        def load_and_prepare_image(path, scaled_width, scaled_height, x, y, width, height):
            img = Image.open(path)
            img = img.resize((scaled_width, scaled_height), Image.BICUBIC)
            img = img.crop((x, y, x + width, y + height))
            
            return img

        ######### Chess Board Code ###########
        self.chessback = Image.open("./images/8-bit_chess.png")
        scaled_width = self.width
        scaled_height = self.chessback.height * self.width // self.chessback.width
        self.chessback = self.chessback.resize((scaled_width, scaled_height), Image.BICUBIC)
        x = scaled_width // 2 - self.width // 2
        y = scaled_height // 2 - self.height // 2
        self.chessback = self.chessback.crop((x, y, x + self.width, y + self.height))
        ######### Change Alpha Value ################
        self.chessback = self.chessback.convert("RGBA")
        background = Image.new("RGBA", self.chessback.size, (0, 0, 0, 255))
        alpha = 120
        self.chessback.putalpha(alpha)
        self.chessback = Image.alpha_composite(background, self.chessback)
        self.chessback = self.chessback.convert("RGB")

        ####### Victory Code #######
        self.victory = Image.open("./images/victory.webp")
        self.victory = self.victory.resize((scaled_width, scaled_height), Image.BICUBIC)
        self.victory = self.victory.crop((x, y, x + self.width, y + self.height))
        self.victory_rot = self.victory.rotate(270)  ## Copy for rotation


        ####### Loss Code #######
        self.lose = Image.open("./images/sad_pic.jpg")
        self.lose = self.lose.resize((scaled_width, scaled_height), Image.BICUBIC)
        self.lose = self.lose.crop((x, y, x + self.width, y + self.height))
        self.lose_left_rot = self.lose.rotate(25)
        self.lose_right_rot = self.lose.rotate(-25)


        ###### Off screen #########
        self.black = Image.new("RGB", (self.width, self.height), (0, 0, 0))

        ###### Draw Image ########
        self.draw = Image.open("./images/draw.png")
        self.draw = self.draw.resize((scaled_width, scaled_height), Image.BICUBIC)
        self.draw = self.draw.crop((x, y, x + self.width, y + self.height))


        ### LOAD NNUE MODEL IMAGES ###
        ##### BOBBY FISCHER ######
        self.Bobby_Fischer = load_and_prepare_image(
            "./images/Bobby_Fischer.png", scaled_width, scaled_height, x, y, self.width, self.height)

        ##### BOBBY FISCHER ######
        self.Boris_Spassky = load_and_prepare_image(
            "./images/Boris_Spassky.png", scaled_width, scaled_height, x, y, self.width, self.height )
        
        ##### HOU YIFAN ######
        self.Hou_Yifan = load_and_prepare_image(
            "./images/Hou_Yifan.png", scaled_width, scaled_height, x, y, self.width, self.height)
        
        ##### JUDIT POLGAR ######
        self.Judit_Polgar = load_and_prepare_image(
            "./images/Judit_Polgar.png", scaled_width, scaled_height, x, y, self.width, self.height)
        
        ##### KRUSH ######
        self.krush = load_and_prepare_image(
            "./images/Krush.png", scaled_width, scaled_height, x, y, self.width, self.height)

        ##### NAKAMURA ######
        self.Nakamura = load_and_prepare_image(
            "./images/Nakamura.png", scaled_width, scaled_height, x, y, self.width, self.height)

        ##### VISWANATHAN ANAND #####
        self.Viswanathan_Anand = load_and_prepare_image(
            "./images/Viswanathan_Anand.png", scaled_width, scaled_height, x, y, self.width, self.height)

        ##### MAGNUS CARLSEN #####
        self.Magnus_Carlsen = load_and_prepare_image(
            "./images/Magnus_Carlsen.png", scaled_width, scaled_height, x, y, self.width, self.height)
        

        # ###### NNUE: Bobby_Fischer ########
        # self.Bobby_Fischer = Image.open("./images/Bobby_Fischer.png")
        # self.Bobby_Fischer = self.Bobby_Fischer.resize((scaled_width, scaled_height), Image.BICUBIC)
        # self.Bobby_Fischer = self.Bobby_Fischer.crop((x, y, x + self.width, y + self.height))

        # ###### NNUE: Boris_Spassky ########
        # self.Boris_Spassky = Image.open("./images/Boris_Spassky.png")
        # self.Boris_Spassky = self.Boris_Spassky.resize((scaled_width, scaled_height), Image.BICUBIC)
        # self.Boris_Spassky = self.Boris_Spassky.crop((x, y, x + self.width, y + self.height))

        # ###### NNUE: Hou_Yifan ########
        # self.Hou_Yifan = Image.open("./images/Hou_Yifan.png")
        # self.Hou_Yifan = self.Hou_Yifan.resize((scaled_width, scaled_height), Image.BICUBIC)
        # self.Hou_Yifan = self.Hou_Yifan.crop((x, y, x + self.width, y + self.height))

        # ###### NNUE: Judit_Polgar ########
        # self.Judit_Polgar = Image.open("./images/Judit_Polgar.png")
        # self.Judit_Polgar = self.Judit_Polgar.resize((scaled_width, scaled_height), Image.BICUBIC)
        # self.Judit_Polgar = self.Judit_Polgar.crop((x, y, x + self.width, y + self.height))

        # ###### NNUE: Krush ########
        # self.krush = Image.open("./images/Krush.png")
        # self.krush = self.krush.resize((scaled_width, scaled_height), Image.BICUBIC)
        # self.krush = self.krush.crop((x, y, x + self.width, y + self.height))

        # ###### NNUE: Nakamura ########
        # self.Nakamura = Image.open("./images/Nakamura.png")
        # self.Nakamura = self.Nakamura.resize((scaled_width, scaled_height), Image.BICUBIC)
        # self.Nakamura = self.Nakamura.crop((x, y, x + self.width, y + self.height))

        # ###### NNUE: Viswanathan_Anand ########
        # self.Viswanathan_Anand = Image.open("./images/Viswanathan_Anand.png")
        # self.Viswanathan_Anand = self.Viswanathan_Anand.resize((scaled_width, scaled_height), Image.BICUBIC)
        # self.Viswanathan_Anand = self.Viswanathan_Anand.crop((x, y, x + self.width, y + self.height))

    def get_box(self, draw, text, font):
        bbox = draw.multiline_textbbox((0, 0), text, font=font)
        width  = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        return width, height

    def draw_centered_text(self, image, text, BOLD, font_size, fill):
        draw = ImageDraw.Draw(image)
        if font_size not in self.fonts:
            self.fonts[font_size] = ImageFont.truetype(BOLD, font_size)
        font = self.fonts[font_size]
        text_width, text_height = self.get_box(draw, text, font)

        # Center position
        x = (self.width  - text_width)  // 2
        y = (self.height - text_height) // 2

        draw.text((x,y),text,font=font,fill=fill, align="center")

    def turn_off(self):
        self.disp.image(self.black)

    def game_selection(self):
        chess_copy = self.chessback.copy()
        self.draw_centered_text(chess_copy,"Waiting for game \n selection...",BOLD,FONTSIZE - 1,fill="white")
        self.disp.image(chess_copy)


    def show_victory(self, steps=20, delay=0.02):
        # rotate the victory image gradually from 0 → 270 degrees
        for i in range(steps + 1):
            angle = (361 / steps) * i
            frame = self.victory.rotate(angle)
            self.disp.image(frame)
            time.sleep(delay)


    def show_lose(self):
        self.disp.image(self.lose_left_rot)
        time.sleep(0.5)
        self.disp.image(self.lose_right_rot)
        time.sleep(0.5)

    def turn_off(self):
        self.disp.image(self.black)

    def show_score(self, score):
        chess_copy = self.chessback.copy()
        self.draw_centered_text(chess_copy,f"Wins: {score}",BOLD,FONTSIZE+12,fill="white")
        self.disp.image(chess_copy)

    def show_prop(self, prop):
        chess_copy = self.chessback.copy()
        self.draw_centered_text(chess_copy,f"Probability\nWins: {prop}%",BOLD,FONTSIZE+5,fill="white")
        self.disp.image(chess_copy)

    def show_draw(self,):
        self.disp.image(self.draw)

    def show_screen(self, screen_type, value=None, steps=20, delay=0.02):
        match screen_type:
            case "selection":
                self.game_selection()

            case "victory":
                for i in range(steps + 1):
                    angle = (361 / steps) * i
                    frame = self.victory.rotate(angle)
                    self.disp.image(frame)
                    time.sleep(delay)

            case "lose":
                self.disp.image(self.lose_left_rot)
                time.sleep(0.5)
                self.disp.image(self.lose_right_rot)
                time.sleep(0.5)

            case "score":
                self.show_score(value)

            case "prob":
                if value is None:
                    value = 0
                self.show_prop(value)

            case "draw":
                self.show_draw()

            case "off":
                self.turn_off()
            
            case "Bobby_Fischer":
                self.disp.image(self.Bobby_Fischer)
            
            case "Boris_Spassky":
                self.disp.image(self.Boris_Spassky)

            case "Hou_Yifan":
                self.disp.image(self.Hou_Yifan)
            
            case "Judit_Polgar":
                self.disp.image(self.Judit_Polgar)
            
            case "Krush":
                self.disp.image(self.krush)

            case "Nakamura":
                self.disp.image(self.Nakamura)

            case "Viswanathan_Anand":
                self.disp.image(self.Viswanathan_Anand)
            
            case "Magnus_Carlsen":
                self.disp.image(self.Magnus_Carlsen)
                

            case _:
                self.show_draw()


## Header ##
myLCD = LCD()  # create LCD object
myLCD.turn_off()
## init socket that recieves 
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((HOST, PORT))
s.listen(1)

# recieve input from socket as screentype   
conn, addr = s.accept()
screen_type = None
conn.settimeout(0.1)
#buffer = ""
### Poll for new screentype
### if screen type is new, send to LCD, else, send keep running current LCD

while True:
    #buffer = ""
    try:
        data = conn.recv(1024)
        data_dec = data.decode().strip()

        #buffer += data.decode()
        buffer = data.decode()

        while "\n" in buffer:
            #msg, buffer = buffer.split("\n", 2)
            msg, buffer = buffer.split("\n", 1)

            msg = msg.strip()
            buffer = buffer.strip()
            if msg:
                screen_type = msg
                print("Game Mode:", screen_type)
                print("SCORE: ", buffer)
                
 
    except socket.timeout:
        pass
    

    if screen_type:
        myLCD.show_screen(screen_type, value = buffer)
    # if buffer is not None:
    #     myLCD.show_screen(screen_type, value = buffer ) ## Send what was recieved from socket to LCD code to update screen WITH SCORE

    # else:
    #     myLCD.show_screen(screen_type ) ## Send what was recieved from socket to LCD code to update screen

        
conn.close()
s.close()
print("code is done")
