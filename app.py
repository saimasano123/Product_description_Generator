from flask import Flask, render_template, request, redirect, url_for
from generator import DescriptionGenerator

app = Flask(__name__)

generator = DescriptionGenerator()

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        product_name = request.form.get('product_name', '').strip()
        keywords = request.form.get('keywords', '').strip()
        tone = request.form.get('tone', 'Neutral')
        mode = request.form.get('mode', 'template')

        if not product_name:
            return render_template('index.html', error='Please provide a product name.', product_name=product_name, keywords=keywords, tone=tone, mode=mode)

        description = generator.generate(product_name, keywords, tone, mode)
        return render_template('result.html', product_name=product_name, keywords=keywords, tone=tone, mode=mode, description=description)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)
