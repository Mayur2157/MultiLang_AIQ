"""BharatQA application entry point."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.app import create_app

# Create app instance
app = create_app(os.getenv('FLASK_ENV', 'development'))

if __name__ == '__main__':
    # Run the application
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000)),
        debug=app.config['DEBUG']
    )
