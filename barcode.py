BENGALI_TO_ENGLISH = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

def normalize(barcode):
    return barcode.strip().translate(BENGALI_TO_ENGLISH)

def main():
    print("Barcode Scanner Ready")
    print("-" * 40)

    while True:
        try:
            barcode = normalize(input("Scan: "))
            if barcode:
                print(f"Barcode: {barcode}")
                print("-" * 40)
        except KeyboardInterrupt:
            print("\nExited.")
            break

if __name__ == "__main__":
    main()
