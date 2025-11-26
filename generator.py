import os
import requests
from typing import Optional

class DescriptionGenerator:
    """Generates product descriptions via two modes: 'template' or 'ollama'.

    - template: deterministic, tone-aware descriptions.
    - ollama: calls a local LLM server (http://localhost:11434) when available.
    """

    def __init__(self, model_name: Optional[str] = None, ollama_url: Optional[str] = None):
        self.model_name = model_name or os.getenv('OLLAMA_MODEL', 'llama3.2')
        self.ollama_url = ollama_url or os.getenv('OLLAMA_URL', 'http://localhost:11434')
        self.use_ollama = self._check_ollama()

    def _check_ollama(self) -> bool:
        """Check if Ollama is running and accessible."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=2)
            return response.status_code == 200
        except Exception:
            return False

    def _build_prompt(self, product_name: str, keywords: str, tone: str) -> str:
        kw_text = ', '.join([k.strip() for k in keywords.split(',') if k.strip()]) if keywords else ''

        # Use one-shot example to show the model exactly what we want
        prompt = f"""Example:
Product: wireless mouse
Features: ergonomic, RGB lighting, high DPI
Tone: friendly
Output: Experience ultimate comfort with our wireless mouse! Designed with an ergonomic shape that fits perfectly in your hand, it features stunning RGB lighting and high DPI precision for smooth, responsive control. Perfect for gaming, work, or everyday use, this mouse delivers reliability and style in one sleek package.

Now write a similar product description:
Product: {product_name}"""
        
        if kw_text:
            prompt += f"\nFeatures: {kw_text}"
        
        prompt += f"\nTone: {tone.lower()}\nOutput:"
        
        return prompt

    def generate(self, product_name: str, keywords: str = '', tone: str = 'Neutral', mode: str = 'template') -> str:
        """Generate a description.

        mode: 'template' (default) or 'ollama'
        """
        if mode == 'ollama' and self.use_ollama:
            prompt = self._build_prompt(product_name, keywords, tone)
            try:
                response = requests.post(
                    f"{self.ollama_url}/api/generate",
                    json={
                        "model": self.model_name,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.7,
                            "top_p": 0.9,
                            "num_predict": 150,
                            "stop": ["\n\n", "Instructions:", "Note:", "Example:"]
                        }
                    },
                    timeout=30
                )

                if response.status_code == 200:
                    result = response.json()
                    description = result.get('response', '').strip()

                    if description:
                        lines = description.split('\n')
                        clean_lines = []
                        for line in lines:
                            s = line.strip()
                            if any(skip in s.lower() for skip in [
                                'instruction', 'note:', 'example:', "here is", "here's",
                                'product description:', 'output:', 'product:', 'features:', 'tone:',
                                'keep it between', 'include details', 'try to include'
                            ]):
                                continue
                            if s and len(s) > 20:
                                clean_lines.append(s)

                        if clean_lines:
                            description = ' '.join(clean_lines)
                            sentences = description.split('.')
                            if len(sentences) > 4:
                                description = '.'.join(sentences[:4]) + '.'
                            return description

                # Fallback if bad response
                return self._fallback(product_name, keywords, tone)
            except Exception:
                return self._fallback(product_name, keywords, tone)

        # Default: template mode
        return self._fallback(product_name, keywords, tone)

    def _fallback(self, product_name: str, keywords: str, tone: str, error: Optional[str] = None) -> str:
        kw_list = [k.strip() for k in keywords.split(',') if k.strip()]
        
        # Build opening based on tone
        if tone.lower() == 'friendly':
            opening = f"Meet the {product_name} – your new favorite companion!"
            style = "friendly and approachable"
        elif tone.lower() == 'luxury':
            opening = f"Introducing the {product_name}, where elegance meets performance."
            style = "sophisticated and premium"
        elif tone.lower() == 'energetic':
            opening = f"Get ready to experience the amazing {product_name}!"
            style = "dynamic and exciting"
        else:  # Neutral
            opening = f"The {product_name} is designed to meet your needs."
            style = "professional and clear"
        
        # Build features sentence
        if kw_list:
            if len(kw_list) == 1:
                features = f"With {kw_list[0]}, this product delivers exceptional value."
            elif len(kw_list) == 2:
                features = f"Featuring {kw_list[0]} and {kw_list[1]}, it's built for your lifestyle."
            else:
                features = f"Featuring {', '.join(kw_list[:-1])}, and {kw_list[-1]}, it's everything you need."
        else:
            features = "Built with quality and attention to detail, it exceeds expectations."
        
        # Build closing based on tone
        if tone.lower() == 'friendly':
            closing = "Perfect for everyday use, it's reliable, comfortable, and always ready when you are!"
        elif tone.lower() == 'luxury':
            closing = "Experience the perfect blend of craftsmanship and innovation – because you deserve the best."
        elif tone.lower() == 'energetic':
            closing = "Don't wait – upgrade your experience today and feel the difference!"
        else:
            closing = "Ideal for daily use, it offers dependable performance and long-lasting quality."
        
        description = f"{opening} {features} {closing}"
        
        return description
