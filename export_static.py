import os
import shutil
import django
from django.test import Client

# Set settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio_project.settings')
django.setup()

def export_site():
    print("Starting static export of Django portfolio website...")
    
    # Define directories
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dist_dir = os.path.join(base_dir, 'dist')
    
    # Recreate the dist directory
    if os.path.exists(dist_dir):
        print(f"Cleaning up existing dist directory at: {dist_dir}")
        shutil.rmtree(dist_dir)
    os.makedirs(dist_dir, exist_ok=True)
    
    # 1. Fetch index page content via Django's Test Client
    print("Rendering landing page via Django client...")
    client = Client()
    response = client.get('/')
    
    if response.status_code != 200:
        raise Exception(f"Failed to render homepage. Status code: {response.status_code}")
        
    html_content = response.content.decode('utf-8')
    
    # 2. Make paths relative so the HTML works both locally (file:///) and when hosted on Netlify
    print("Re-writing URLs to use relative paths for static/media...")
    html_content = html_content.replace('href="/static/', 'href="static/')
    html_content = html_content.replace('src="/static/', 'src="static/')
    html_content = html_content.replace('src="/media/', 'src="media/')
    html_content = html_content.replace('href="/media/', 'href="media/')
    
    # Save the index.html file
    index_path = os.path.join(dist_dir, 'index.html')
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"Index HTML successfully written to: {index_path}")
    
    # 3. Copy Static Assets
    project_static_dir = os.path.join(base_dir, 'static')
    dist_static_dir = os.path.join(dist_dir, 'static')
    
    if os.path.exists(project_static_dir):
        print(f"Copying static files from {project_static_dir} to {dist_static_dir}...")
        shutil.copytree(project_static_dir, dist_static_dir)
        print("Static files copied successfully.")
    else:
        print("Warning: Project 'static' directory not found.")
        
    # 4. Copy Media Assets (profile pic, project images)
    project_media_dir = os.path.join(base_dir, 'media')
    dist_media_dir = os.path.join(dist_dir, 'media')
    
    if os.path.exists(project_media_dir):
        print(f"Copying media files from {project_media_dir} to {dist_media_dir}...")
        shutil.copytree(project_media_dir, dist_media_dir)
        print("Media files copied successfully.")
    else:
        print("Warning: Project 'media' directory not found.")
        
    print("\nStatic export completed successfully! The 'dist' directory is ready for Netlify deployment.")
    print("Make sure to publish the 'dist' folder on Netlify.")

if __name__ == '__main__':
    export_site()
