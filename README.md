# Scafflux - A ReactTS + PHP Starter Kit Utility

**Scafflux** is a starter kit utility that I've developed over the course of one year, as a side project to speed up my freelance Web projects, specifically their "boot up" phase. This utility program aims to speed the bootstrapping of a greenlit project by performing the necessary package installations and copying pre-made modules before the developer(s) start coding the Web application.

## A Short History

I've originally did a little initializer program for **Python Selenium** applications as a side project. Then, as I moved onto developing Web applications with PHP, I've started designing a project initializer for PHP projects. Initially starting with a little program that was able to standardize the layout of the project, it eventually grew into something that could:
* Install Composer packages
* Install pre-made modules into the project as options
* Create a MySQL database with a few pre-defined tables7

And as I moved onto React for front-end, I've refined my PHP initializer into **Scafflux**.

## What Can It Do?

As of v0.3.1, which is in the repo that you're seeing right now, Scafflux can;
* Initialize a Git repo
* Run an automated sequence of Vite -> TailwindCSS + DaisyUI -> ExpressJS -> React-Router-Dom package installation pipeline
* Perform little modifications on vite.config.ts and index.css for the app to recognize Tailwind and DaisyUI
* Install PHPMailer via Composer
* Copy-paste a pre-made skeleton in the app's repo (a "files" folder with "php" and "util" subfolders within the compiled app's directory)
* And save you quite a few hours and thousands of AI tokens :)

## How to Use?

You can compile this application with Pyinstaller into exe, paste the result into any folder you want, and add that directory into PATH.

The script is as follows: `pyinstaller --name scafflux --onefile main.py`

Then, depending on your workflow, you need to make your own skeletons into files/php and files/util folders (which is why I didn't include them in this repo). Eg. your database CRUD class, your admin panel, your standard ReactTS components.

## Licensing

This application is distributed with **GPLv3** license.
