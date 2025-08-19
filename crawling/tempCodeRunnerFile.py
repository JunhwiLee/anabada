
schedule.every().hour.at(":50").do(update_bias)
schedule.every().hour.at(":55").do(update_bias)

while True: