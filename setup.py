#!/usr/bin/python3

import os
import sys
import io
from setuptools import setup
from setuptools.command.install import install


class ManPageGenerator(install):

    def run(self):
        """TODO: Implement this function"""
        # First run the normal install
        install.run(self)
        
        # Try to generate man pages
        try:
            self.pandocify()
        except Exception as e:
            print(f"Warning: Could not generate man pages: {e}")

    def pandocify(self):
        """TODO: Implement this function"""
        import subprocess
        import tempfile
        
        # Check if pandoc is available
        try:
            subprocess.run(['pandoc', '--version'], 
                         capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError("pandoc not found - cannot generate man pages")
        
        # Create temporary directory for man page generation
        with tempfile.TemporaryDirectory() as tmpdir:
            man_file = os.path.join(tmpdir, 'uji.1')
            
            # Convert README.md to man page format
            try:
                subprocess.run([
                    'pandoc', 
                    'README.md',
                    '-s', '-t', 'man',
                    '-o', man_file
                ], check=True, cwd='.')
                
                # Create man page directory
                man_dir = os.path.join(self.install_data, 'share', 'man', 'man1')
                os.makedirs(man_dir, exist_ok=True)
                
                # Copy man page to installation directory
                import shutil
                final_man_file = os.path.join(man_dir, 'uji.1')
                shutil.copy2(man_file, final_man_file)
                
                # Add to data_files for tracking
                if hasattr(self.distribution, 'data_files'):
                    if self.distribution.data_files is None:
                        self.distribution.data_files = []
                    self.distribution.data_files.append(
                        ('share/man/man1', [final_man_file])
                    )
                
            except subprocess.CalledProcessError as e:
                raise RuntimeError(f"pandoc conversion failed: {e}")


setup(name='uji',
      version='0.2.1',
      description='Checklist tracker',
      long_description=open('README.md', 'r').read(),
      long_description_content_type='text/markdown',
      url='http://github.com/whot/uji',
      author='The uji authors',
      author_email='check.the@git.history',
      license='MIT',
      py_modules=['uji'],
      entry_points={
          'console_scripts': [
              'uji = uji:main',
          ]
      },
      classifiers=[
          'Development Status :: 3 - Alpha',
          'License :: OSI Approved :: GNU General Public License v2 or later (GPLv2+)',
          'Programming Language :: Python :: 3',
          'Programming Language :: Python :: 3.6'
      ],
      data_files=[],  # man pages are added on success
      python_requires='>=3.6',
      include_package_data=True,
      install_requires=['pyyaml', 'GitPython', 'click', 'curtsies'],
      cmdclass=dict(
          install=ManPageGenerator,
      )
      )
